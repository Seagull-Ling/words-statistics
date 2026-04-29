import random
import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from collections import defaultdict
from .data_loader import VocabularyData, ExamData

@dataclass
class ExamTestSession:
    selected_years: List[int] = field(default_factory=list)
    selected_types: List[str] = field(default_factory=list)
    questions: List[Dict] = field(default_factory=list)
    current_index: int = 0
    answers: List[Dict] = field(default_factory=list)
    total_questions: int = 10
    score: int = 0

EXAM_TYPES = {
    "reading": {
        "name": "阅读理解",
        "keywords": ["reading", "comprehension", "passage", "text", "文章", "阅读"]
    },
    "translation": {
        "name": "翻译",
        "keywords": ["translation", "translate", "翻译"]
    },
    "writing": {
        "name": "写作",
        "keywords": ["writing", "composition", "essay", "write", "写作", "作文"]
    },
    "vocabulary": {
        "name": "词汇",
        "keywords": ["vocabulary", "structure", "填空", "词汇", "结构"]
    },
    "cloze": {
        "name": "完形填空",
        "keywords": ["cloze", "use of english", "完形"]
    }
}

class ExamService:
    def __init__(
        self, 
        vocab_dict: Dict[str, VocabularyData],
        exam_data_list: List[ExamData]
    ):
        self.vocab_dict = vocab_dict
        self.exam_data_list = exam_data_list
        self.sessions: Dict[str, ExamTestSession] = {}
        
        self._build_year_word_index()
    
    def _build_year_word_index(self):
        self.year_words = defaultdict(set)
        self.year_word_freq = defaultdict(lambda: defaultdict(int))
        
        for exam in self.exam_data_list:
            for word, freq in exam.word_freq.items():
                self.year_words[exam.year].add(word)
                self.year_word_freq[exam.year][word] = freq
    
    def get_available_years(self) -> List[Dict]:
        return [
            {"year": exam.year, "word_count": len(exam.words)}
            for exam in self.exam_data_list
        ]
    
    def get_available_types(self) -> List[Dict]:
        return [
            {"type": type_id, "name": type_info["name"]}
            for type_id, type_info in EXAM_TYPES.items()
        ]
    
    def _get_words_by_year(self, years: List[int]) -> Dict[str, int]:
        words_freq = defaultdict(int)
        
        for year in years:
            for word, freq in self.year_word_freq[year].items():
                words_freq[word] += freq
        
        return dict(words_freq)
    
    def _filter_by_type(self, exam_data: ExamData, exam_type: str) -> List[str]:
        type_info = EXAM_TYPES.get(exam_type)
        if not type_info:
            return exam_data.words
        
        keywords = type_info["keywords"]
        content_lower = exam_data.content.lower()
        
        sections = re.split(r'section\s+\w+', content_lower, flags=re.IGNORECASE)
        
        relevant_sections = []
        for section in sections:
            for keyword in keywords:
                if keyword.lower() in section:
                    relevant_sections.append(section)
                    break
        
        if relevant_sections:
            all_text = " ".join(relevant_sections)
            words = re.findall(r'[a-zA-Z]+', all_text.lower())
            return list(set(words))
        
        return exam_data.words
    
    def _generate_exam_question(self, word: str) -> Optional[Dict]:
        vocab_data = self.vocab_dict.get(word.lower())
        if not vocab_data or not vocab_data.definition:
            return None
        
        definition = vocab_data.definition
        
        all_words = [
            w for w in self.vocab_dict.values() 
            if w.word != word and w.definition
        ]
        
        distractors = random.sample(all_words, min(3, len(all_words)))
        distractor_words = [w.word for w in distractors]
        
        options = [word] + distractor_words
        random.shuffle(options)
        
        correct_index = options.index(word)
        
        return {
            "word": word,
            "definition": definition,
            "pos": vocab_data.pos,
            "options": options,
            "correct_index": correct_index,
            "correct_answer": word,
            "frequency": vocab_data.frequency
        }
    
    def start_exam_test(
        self, 
        session_id: str,
        years: List[int] = None,
        exam_types: List[str] = None,
        num_questions: int = 10
    ) -> Dict:
        session = ExamTestSession(
            selected_years=years or [],
            selected_types=exam_types or [],
            total_questions=num_questions
        )
        self.sessions[session_id] = session
        
        candidate_words = set()
        
        if not years:
            years = [exam.year for exam in self.exam_data_list]
        
        for year in years:
            exam = next((e for e in self.exam_data_list if e.year == year), None)
            if exam:
                if exam_types:
                    for exam_type in exam_types:
                        type_words = self._filter_by_type(exam, exam_type)
                        candidate_words.update(type_words)
                else:
                    candidate_words.update(exam.words)
        
        vocab_words = [
            w for w in candidate_words 
            if w.lower() in self.vocab_dict and self.vocab_dict[w.lower()].definition
        ]
        
        if len(vocab_words) < num_questions:
            vocab_words = list(self.vocab_dict.keys())
        
        selected_words = random.sample(vocab_words, min(num_questions, len(vocab_words)))
        
        questions = []
        for word in selected_words:
            question = self._generate_exam_question(word)
            if question:
                questions.append(question)
        
        session.questions = questions
        session.current_index = 0
        
        return self._get_session_state(session_id)
    
    def _get_session_state(self, session_id: str) -> Dict:
        session = self.sessions.get(session_id)
        if not session:
            return {"error": "Session not found"}
        
        result = {
            "selected_years": session.selected_years,
            "selected_types": session.selected_types,
            "total_questions": session.total_questions,
            "current_index": session.current_index,
            "answers_count": len(session.answers),
            "score": session.score
        }
        
        if session.current_index < len(session.questions):
            question = session.questions[session.current_index]
            result["current_question"] = {
                "question_number": session.current_index + 1,
                "definition": question["definition"],
                "pos": question["pos"],
                "options": question["options"],
                "frequency": question.get("frequency", 0)
            }
        else:
            result["test_completed"] = True
            result["result"] = self._calculate_exam_result(session_id)
        
        return result
    
    def submit_exam_answer(self, session_id: str, selected_index: int) -> Dict:
        session = self.sessions.get(session_id)
        if not session:
            return {"error": "Session not found"}
        
        if session.current_index >= len(session.questions):
            return {
                "test_completed": True,
                "message": "测试已完成",
                "result": self._calculate_exam_result(session_id)
            }
        
        question = session.questions[session.current_index]
        is_correct = selected_index == question["correct_index"]
        
        session.answers.append({
            "question_index": session.current_index,
            "word": question["word"],
            "selected_index": selected_index,
            "correct_index": question["correct_index"],
            "is_correct": is_correct,
            "selected_answer": question["options"][selected_index] if selected_index < len(question["options"]) else "",
            "correct_answer": question["correct_answer"]
        })
        
        if is_correct:
            session.score += 10
        
        session.current_index += 1
        
        result = {
            "is_correct": is_correct,
            "correct_answer": question["correct_answer"],
            "word_definition": question["definition"],
            "message": "回答正确！+10分" if is_correct else f"回答错误。正确答案是：{question['correct_answer']}"
        }
        
        result.update(self._get_session_state(session_id))
        return result
    
    def _calculate_exam_result(self, session_id: str) -> Dict:
        session = self.sessions.get(session_id)
        if not session:
            return {"error": "Session not found"}
        
        total = len(session.answers)
        correct = sum(1 for a in session.answers if a["is_correct"])
        
        accuracy = correct / total if total > 0 else 0
        
        wrong_words = [
            {
                "word": a["word"],
                "your_answer": a["selected_answer"],
                "correct_answer": a["correct_answer"]
            }
            for a in session.answers if not a["is_correct"]
        ]
        
        return {
            "total_score": session.score,
            "max_score": total * 10,
            "correct_count": correct,
            "total_count": total,
            "accuracy": round(accuracy * 100, 1),
            "wrong_words": wrong_words,
            "selected_years": session.selected_years,
            "selected_types": session.selected_types
        }
    
    def get_high_frequency_words(
        self, 
        years: List[int] = None,
        top_n: int = 20
    ) -> List[Dict]:
        if not years:
            years = [exam.year for exam in self.exam_data_list]
        
        word_freq = defaultdict(int)
        
        for year in years:
            for word, freq in self.year_word_freq[year].items():
                word_freq[word] += freq
        
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        
        result = []
        for word, freq in sorted_words[:top_n]:
            vocab_data = self.vocab_dict.get(word.lower())
            if vocab_data:
                result.append({
                    "word": word,
                    "definition": vocab_data.definition,
                    "pos": vocab_data.pos,
                    "frequency": freq
                })
            else:
                result.append({
                    "word": word,
                    "definition": "暂无释义",
                    "pos": "",
                    "frequency": freq
                })
        
        return result
