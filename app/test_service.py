import random
import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from .data_loader import VocabularyData, ExamData

@dataclass
class VocabLevelTest:
    questions: List[Dict] = field(default_factory=list)
    current_index: int = 0
    answers: List[Dict] = field(default_factory=list)
    total_questions: int = 20
    easy_words: List[VocabularyData] = field(default_factory=list)
    medium_words: List[VocabularyData] = field(default_factory=list)
    hard_words: List[VocabularyData] = field(default_factory=list)

@dataclass
class LevelResult:
    estimated_vocab_size: int
    level: str
    accuracy: float
    details: Dict = field(default_factory=dict)

class TestService:
    def __init__(
        self, 
        vocab_dict: Dict[str, VocabularyData],
        exam_data_list: List[ExamData]
    ):
        self.vocab_dict = vocab_dict
        self.exam_data_list = exam_data_list
        self.tests: Dict[str, VocabLevelTest] = {}
        self.easy_words: List[VocabularyData] = []
        self.medium_words: List[VocabularyData] = []
        self.hard_words: List[VocabularyData] = []
        
        self._classify_words_by_difficulty()
    
    def _classify_words_by_difficulty(self):
        word_freq = {}
        for exam in self.exam_data_list:
            for word, freq in exam.word_freq.items():
                word_freq[word] = word_freq.get(word, 0) + freq
        
        all_words = list(self.vocab_dict.values())
        
        for word in all_words:
            freq = word_freq.get(word.word, 0)
            if freq >= 5:
                self.easy_words.append(word)
            elif freq >= 2:
                self.medium_words.append(word)
            else:
                self.hard_words.append(word)
        
        if len(self.easy_words) < 50:
            self.easy_words = all_words[:int(len(all_words)*0.4)]
        if len(self.medium_words) < 50:
            self.medium_words = all_words[int(len(all_words)*0.4):int(len(all_words)*0.7)]
        if len(self.hard_words) < 50:
            self.hard_words = all_words[int(len(all_words)*0.7):]
    
    def _generate_multiple_choice_question(self, word: VocabularyData, difficulty: str) -> Dict:
        correct_def = word.definition
        
        all_definitions = [
            w.definition for w in self.vocab_dict.values() 
            if w.word != word.word and w.definition
        ]
        
        distractors = random.sample(all_definitions, min(3, len(all_definitions)))
        
        options = [correct_def] + distractors
        random.shuffle(options)
        
        correct_index = options.index(correct_def)
        
        return {
            "word": word.word,
            "pos": word.pos,
            "options": options,
            "correct_index": correct_index,
            "correct_answer": correct_def,
            "difficulty": difficulty
        }
    
    def _generate_definition_to_word_question(self, word: VocabularyData, difficulty: str) -> Dict:
        definition = word.definition
        
        all_words = [
            w for w in self.vocab_dict.values() 
            if w.word != word.word
        ]
        
        distractors = random.sample(all_words, min(3, len(all_words)))
        distractor_words = [w.word for w in distractors]
        
        options = [word.word] + distractor_words
        random.shuffle(options)
        
        correct_index = options.index(word.word)
        
        return {
            "definition": definition,
            "pos": word.pos,
            "options": options,
            "correct_index": correct_index,
            "correct_answer": word.word,
            "difficulty": difficulty,
            "question_type": "definition_to_word"
        }
    
    def start_level_test(self, session_id: str, num_questions: int = 20) -> Dict:
        test = VocabLevelTest(total_questions=num_questions)
        self.tests[session_id] = test
        
        questions = []
        
        easy_count = num_questions // 3
        medium_count = num_questions // 3
        hard_count = num_questions - easy_count - medium_count
        
        if len(self.easy_words) >= easy_count:
            selected_easy = random.sample(self.easy_words, easy_count)
            for word in selected_easy:
                questions.append(self._generate_definition_to_word_question(word, "easy"))
        
        if len(self.medium_words) >= medium_count:
            selected_medium = random.sample(self.medium_words, medium_count)
            for word in selected_medium:
                questions.append(self._generate_definition_to_word_question(word, "medium"))
        
        if len(self.hard_words) >= hard_count:
            selected_hard = random.sample(self.hard_words, hard_count)
            for word in selected_hard:
                questions.append(self._generate_definition_to_word_question(word, "hard"))
        
        random.shuffle(questions)
        test.questions = questions[:num_questions]
        test.current_index = 0
        
        return self._get_test_state(session_id)
    
    def _get_test_state(self, session_id: str) -> Dict:
        test = self.tests.get(session_id)
        if not test:
            return {"error": "Test not found"}
        
        result = {
            "total_questions": test.total_questions,
            "current_index": test.current_index,
            "answers_count": len(test.answers),
        }
        
        if test.current_index < len(test.questions):
            question = test.questions[test.current_index]
            result["current_question"] = {
                "question_number": test.current_index + 1,
                "definition": question.get("definition", ""),
                "pos": question.get("pos", ""),
                "options": question.get("options", []),
                "difficulty": question.get("difficulty", "medium")
            }
        else:
            result["test_completed"] = True
            result["result"] = self._calculate_result(session_id)
        
        return result
    
    def submit_answer(self, session_id: str, selected_index: int) -> Dict:
        test = self.tests.get(session_id)
        if not test:
            return {"error": "Test not found"}
        
        if test.current_index >= len(test.questions):
            return {
                "test_completed": True,
                "message": "测试已完成",
                "result": self._calculate_result(session_id)
            }
        
        question = test.questions[test.current_index]
        is_correct = selected_index == question["correct_index"]
        
        test.answers.append({
            "question_index": test.current_index,
            "word": question.get("word", question.get("correct_answer", "")),
            "selected_index": selected_index,
            "correct_index": question["correct_index"],
            "is_correct": is_correct,
            "difficulty": question["difficulty"]
        })
        
        test.current_index += 1
        
        result = {
            "is_correct": is_correct,
            "correct_answer": question["correct_answer"],
            "message": "回答正确！" if is_correct else f"回答错误。正确答案是：{question['correct_answer']}"
        }
        
        result.update(self._get_test_state(session_id))
        return result
    
    def _calculate_result(self, session_id: str) -> Dict:
        test = self.tests.get(session_id)
        if not test:
            return {"error": "Test not found"}
        
        total = len(test.answers)
        correct = sum(1 for a in test.answers if a["is_correct"])
        
        easy_correct = sum(1 for a in test.answers if a["difficulty"] == "easy" and a["is_correct"])
        easy_total = sum(1 for a in test.answers if a["difficulty"] == "easy")
        
        medium_correct = sum(1 for a in test.answers if a["difficulty"] == "medium" and a["is_correct"])
        medium_total = sum(1 for a in test.answers if a["difficulty"] == "medium")
        
        hard_correct = sum(1 for a in test.answers if a["difficulty"] == "hard" and a["is_correct"])
        hard_total = sum(1 for a in test.answers if a["difficulty"] == "hard")
        
        accuracy = correct / total if total > 0 else 0
        
        easy_accuracy = easy_correct / easy_total if easy_total > 0 else 0
        medium_accuracy = medium_correct / medium_total if medium_total > 0 else 0
        hard_accuracy = hard_correct / hard_total if hard_total > 0 else 0
        
        if accuracy >= 0.9:
            level = "高级"
            estimated_vocab = 5500
        elif accuracy >= 0.7:
            level = "中高级"
            estimated_vocab = 4500
        elif accuracy >= 0.5:
            level = "中级"
            estimated_vocab = 3500
        elif accuracy >= 0.3:
            level = "初级"
            estimated_vocab = 2500
        else:
            level = "入门"
            estimated_vocab = 1500
        
        if hard_accuracy >= 0.7:
            estimated_vocab += 500
        elif medium_accuracy >= 0.7:
            estimated_vocab += 200
        
        return {
            "level": level,
            "estimated_vocab_size": estimated_vocab,
            "total_accuracy": round(accuracy * 100, 1),
            "correct_count": correct,
            "total_count": total,
            "breakdown": {
                "easy": {
                    "correct": easy_correct,
                    "total": easy_total,
                    "accuracy": round(easy_accuracy * 100, 1)
                },
                "medium": {
                    "correct": medium_correct,
                    "total": medium_total,
                    "accuracy": round(medium_accuracy * 100, 1)
                },
                "hard": {
                    "correct": hard_correct,
                    "total": hard_total,
                    "accuracy": round(hard_accuracy * 100, 1)
                }
            },
            "recommendation": self._get_recommendation(level, accuracy)
        }
    
    def _get_recommendation(self, level: str, accuracy: float) -> str:
        if level == "高级":
            return "您的词汇量已达到高级水平，建议：1) 重点复习高频考点词汇；2) 加强真题中的长难句理解；3) 进行模拟考试练习。"
        elif level == "中高级":
            return "您的词汇量处于中高级水平，建议：1) 系统复习考研核心词汇；2) 重点突破中高难度词汇；3) 结合真题语境记忆单词。"
        elif level == "中级":
            return "您的词汇量处于中级水平，建议：1) 从基础词汇开始巩固；2) 制定每日学习计划；3) 结合例句和语境学习；4) 使用记忆卡片辅助记忆。"
        elif level == "初级":
            return "您的词汇量处于初级水平，建议：1) 先掌握考研英语基础词汇；2) 使用背单词软件或APP辅助学习；3) 每天坚持学习，循序渐进；4) 多阅读简单英文文章。"
        else:
            return "您正处于入门阶段，建议：1) 从最基础的英语词汇开始学习；2) 可以使用初中英语教材打基础；3) 培养良好的学习习惯；4) 不要急于求成，稳扎稳打。"
