import random
import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from .data_loader import (
    VocabularyData, 
    ExamData, 
    get_word_examples, 
    build_synonym_antonym_dict,
    get_root_analysis
)

@dataclass
class WordStudySession:
    current_word: Optional[VocabularyData] = None
    attempts: int = 0
    hints_used: List[str] = field(default_factory=list)
    correct_count: int = 0
    wrong_count: int = 0
    total_count: int = 0
    wrong_words: List[Dict] = field(default_factory=list)

class WordService:
    def __init__(
        self, 
        vocab_dict: Dict[str, VocabularyData],
        exam_data_list: List[ExamData]
    ):
        self.vocab_dict = vocab_dict
        self.exam_data_list = exam_data_list
        self.synonym_dict = build_synonym_antonym_dict()
        self.sessions: Dict[str, WordStudySession] = {}
    
    def get_random_word(self, exclude_words: List[str] = None) -> Optional[VocabularyData]:
        if exclude_words is None:
            exclude_words = []
        
        available_words = [w for w in self.vocab_dict.values() if w.word not in exclude_words]
        if not available_words:
            available_words = list(self.vocab_dict.values())
        
        if not available_words:
            return None
        
        word = random.choice(available_words)
        
        examples = get_word_examples(word.word, self.exam_data_list)
        word.examples = [ex[1] for ex in examples]
        word.years_appeared = [ex[0] for ex in examples]
        
        if word.word in self.synonym_dict:
            word.synonyms, word.antonyms = self.synonym_dict[word.word]
        
        word.root_analysis = get_root_analysis(word.word)
        
        word.frequency = sum(
            exam.word_freq.get(word.word, 0) 
            for exam in self.exam_data_list
        )
        
        return word
    
    def start_study_session(self, session_id: str) -> Dict:
        session = WordStudySession()
        self.sessions[session_id] = session
        
        word = self.get_random_word()
        if word:
            session.current_word = word
        
        return self._get_session_state(session_id)
    
    def _get_session_state(self, session_id: str) -> Dict:
        session = self.sessions.get(session_id)
        if not session:
            return {"error": "Session not found"}
        
        result = {
            "correct_count": session.correct_count,
            "wrong_count": session.wrong_count,
            "total_count": session.total_count,
            "hints_used": session.hints_used,
            "wrong_words": session.wrong_words[-5:],
        }
        
        if session.current_word:
            result["current_word"] = {
                "definition": session.current_word.definition,
                "pos": session.current_word.pos,
                "word_length": len(session.current_word.word),
            }
        else:
            result["current_word"] = None
        
        return result
    
    def check_answer(self, session_id: str, user_answer: str) -> Dict:
        session = self.sessions.get(session_id)
        if not session or not session.current_word:
            return {"error": "No active session or word"}
        
        correct_word = session.current_word.word
        user_answer = user_answer.strip().lower()
        session.attempts += 1
        
        if user_answer == correct_word:
            session.correct_count += 1
            session.total_count += 1
            session.attempts = 0
            session.hints_used = []
            
            result = {
                "correct": True,
                "message": f"答对了！'{correct_word}' 是正确答案。",
                "word_info": self._get_word_info(session.current_word)
            }
            
            session.current_word = self.get_random_word()
            result.update(self._get_session_state(session_id))
            return result
        else:
            session.wrong_count += 1
            
            if session.attempts == 1:
                if user_answer not in session.wrong_words:
                    session.wrong_words.append({
                        "word": correct_word,
                        "wrong_answer": user_answer,
                        "attempts": session.attempts
                    })
            
            hint = self._get_hint(session)
            session.hints_used.append(hint["type"])
            
            return {
                "correct": False,
                "message": f"不太对，再试试看。{hint['message']}",
                "hint": hint,
                "attempts": session.attempts,
                **self._get_session_state(session_id)
            }
    
    def _get_hint(self, session: WordStudySession) -> Dict:
        word = session.current_word
        if not word:
            return {"type": "none", "message": "没有可用提示"}
        
        attempts = session.attempts
        word_str = word.word
        word_len = len(word_str)
        
        if attempts == 1:
            return {
                "type": "length",
                "message": f"这个单词有 {word_len} 个字母。",
                "data": {"length": word_len}
            }
        elif attempts == 2:
            first_letter = word_str[0].upper()
            return {
                "type": "first_letter",
                "message": f"首字母是 '{first_letter}'。",
                "data": {"first_letter": first_letter}
            }
        elif attempts == 3:
            last_letter = word_str[-1].upper()
            return {
                "type": "last_letter",
                "message": f"最后一个字母是 '{last_letter}'。",
                "data": {"last_letter": last_letter}
            }
        else:
            reveal_count = min(attempts - 2, word_len - 2)
            revealed = []
            for i, char in enumerate(word_str):
                if i == 0 or i == word_len - 1 or (i < reveal_count and i != 0 and i != word_len - 1):
                    revealed.append(char.upper())
                else:
                    revealed.append("_")
            
            hint_str = " ".join(revealed)
            return {
                "type": "partial_spelling",
                "message": f"单词拼写提示：{hint_str}",
                "data": {"partial_spelling": hint_str}
            }
    
    def _get_word_info(self, word: VocabularyData) -> Dict:
        return {
            "word": word.word,
            "definition": word.definition,
            "pos": word.pos,
            "examples": word.examples[:3] if word.examples else [],
            "years_appeared": word.years_appeared[:3] if word.years_appeared else [],
            "synonyms": word.synonyms,
            "antonyms": word.antonyms,
            "root_analysis": word.root_analysis,
            "frequency": word.frequency
        }
    
    def get_word_detail(self, word_str: str) -> Dict:
        word = self.vocab_dict.get(word_str.lower())
        if not word:
            return {"error": f"单词 '{word_str}' 未找到"}
        
        examples = get_word_examples(word.word, self.exam_data_list)
        word.examples = [ex[1] for ex in examples]
        word.years_appeared = [ex[0] for ex in examples]
        
        if word.word in self.synonym_dict:
            word.synonyms, word.antonyms = self.synonym_dict[word.word]
        
        word.root_analysis = get_root_analysis(word.word)
        
        word.frequency = sum(
            exam.word_freq.get(word.word, 0) 
            for exam in self.exam_data_list
        )
        
        return self._get_word_info(word)
    
    def skip_word(self, session_id: str) -> Dict:
        session = self.sessions.get(session_id)
        if not session:
            return {"error": "Session not found"}
        
        skipped_word = None
        if session.current_word:
            skipped_word = session.current_word.word
            session.wrong_words.append({
                "word": skipped_word,
                "action": "skipped",
                "attempts": session.attempts
            })
        
        session.current_word = self.get_random_word()
        session.attempts = 0
        session.hints_used = []
        
        return {
            "message": f"已跳过单词 '{skipped_word}'",
            "skipped_word": skipped_word,
            **self._get_session_state(session_id)
        }
