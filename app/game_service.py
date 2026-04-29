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
class SpellingGameSession:
    game_type: str = "scrambled"
    current_word: Optional[VocabularyData] = None
    scrambled_letters: List[str] = field(default_factory=list)
    score: int = 0
    streak: int = 0
    total_played: int = 0
    correct_count: int = 0
    time_limit: int = 60
    hints_used: int = 0

@dataclass
class FastSpellingChallenge:
    words: List[Dict] = field(default_factory=list)
    current_index: int = 0
    score: int = 0
    total_questions: int = 10
    time_per_question: int = 10

class GameService:
    def __init__(
        self, 
        vocab_dict: Dict[str, VocabularyData],
        exam_data_list: List[ExamData]
    ):
        self.vocab_dict = vocab_dict
        self.exam_data_list = exam_data_list
        self.synonym_dict = build_synonym_antonym_dict()
        self.spelling_sessions: Dict[str, SpellingGameSession] = {}
        self.fast_challenges: Dict[str, FastSpellingChallenge] = {}
    
    def _get_word_info(self, word: VocabularyData) -> Dict:
        examples = get_word_examples(word.word, self.exam_data_list)
        word.examples = [ex[1] for ex in examples]
        word.years_appeared = [ex[0] for ex in examples]
        
        if word.word in self.synonym_dict:
            word.synonyms, word.antonyms = self.synonym_dict[word.word]
        else:
            word.synonyms = []
            word.antonyms = []
        
        word.root_analysis = get_root_analysis(word.word)
        
        word.frequency = sum(
            exam.word_freq.get(word.word, 0) 
            for exam in self.exam_data_list
        )
        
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
    
    def _get_random_game_word(self, min_length: int = 4, max_length: int = 10) -> Optional[VocabularyData]:
        available_words = [
            w for w in self.vocab_dict.values() 
            if min_length <= len(w.word) <= max_length
        ]
        if not available_words:
            available_words = list(self.vocab_dict.values())
        
        if not available_words:
            return None
        
        return random.choice(available_words)
    
    def _scramble_word(self, word: str) -> List[str]:
        letters = list(word.upper())
        random.shuffle(letters)
        
        while "".join(letters).upper() == word.upper():
            random.shuffle(letters)
        
        return letters
    
    def start_scrambled_game(self, session_id: str) -> Dict:
        session = SpellingGameSession(game_type="scrambled")
        self.spelling_sessions[session_id] = session
        
        word = self._get_random_game_word()
        if word:
            session.current_word = word
            session.scrambled_letters = self._scramble_word(word.word)
        
        return self._get_scrambled_game_state(session_id)
    
    def _get_scrambled_game_state(self, session_id: str) -> Dict:
        session = self.spelling_sessions.get(session_id)
        if not session:
            return {"error": "Session not found"}
        
        result = {
            "game_type": "scrambled",
            "score": session.score,
            "streak": session.streak,
            "total_played": session.total_played,
            "correct_count": session.correct_count,
            "hints_used": session.hints_used,
        }
        
        if session.current_word:
            result["current_puzzle"] = {
                "scrambled_letters": session.scrambled_letters,
                "definition": session.current_word.definition,
                "pos": session.current_word.pos,
                "word_length": len(session.current_word.word),
            }
        else:
            result["current_puzzle"] = None
        
        return result
    
    def check_scrambled_answer(self, session_id: str, user_answer: str) -> Dict:
        session = self.spelling_sessions.get(session_id)
        if not session or not session.current_word:
            return {"error": "No active game"}
        
        correct_word = session.current_word.word
        user_answer = user_answer.strip().upper()
        session.total_played += 1
        
        word_info = self._get_word_info(session.current_word)
        
        if user_answer == correct_word.upper():
            session.correct_count += 1
            session.streak += 1
            
            base_score = 10
            streak_bonus = min(session.streak * 2, 10)
            session.score += base_score + streak_bonus
            
            result = {
                "correct": True,
                "message": f"太棒了！'{correct_word.upper()}' 是正确答案！",
                "score_gained": base_score + streak_bonus,
                "streak": session.streak,
                "word_info": word_info
            }
            
            word = self._get_random_game_word()
            if word:
                session.current_word = word
                session.scrambled_letters = self._scramble_word(word.word)
            else:
                session.current_word = None
            
            result.update(self._get_scrambled_game_state(session_id))
            return result
        else:
            session.streak = 0
            
            return {
                "correct": False,
                "message": f"不太对。正确答案是 '{correct_word.upper()}'。别灰心，继续加油！",
                "correct_answer": correct_word.upper(),
                "word_info": word_info,
                **self._get_scrambled_game_state(session_id)
            }
    
    def get_scrambled_hint(self, session_id: str) -> Dict:
        session = self.spelling_sessions.get(session_id)
        if not session or not session.current_word:
            return {"error": "No active game"}
        
        session.hints_used += 1
        
        hint_type = session.hints_used % 3
        
        if hint_type == 1:
            first_letter = session.current_word.word[0].upper()
            return {
                "hint_type": "first_letter",
                "message": f"首字母提示：单词以 '{first_letter}' 开头",
                "data": {"first_letter": first_letter}
            }
        elif hint_type == 2:
            last_letter = session.current_word.word[-1].upper()
            return {
                "hint_type": "last_letter",
                "message": f"尾字母提示：单词以 '{last_letter}' 结尾",
                "data": {"last_letter": last_letter}
            }
        else:
            vowels = [c for c in session.current_word.word.upper() if c in 'AEIOU']
            if vowels:
                vowel_hint = random.choice(vowels)
                return {
                    "hint_type": "vowel",
                    "message": f"元音提示：单词中包含元音 '{vowel_hint}'",
                    "data": {"vowel": vowel_hint}
                }
            else:
                consonants = [c for c in session.current_word.word.upper() if c not in 'AEIOU']
                if consonants:
                    consonant_hint = random.choice(consonants)
                    return {
                        "hint_type": "consonant",
                        "message": f"辅音提示：单词中包含辅音 '{consonant_hint}'",
                        "data": {"consonant": consonant_hint}
                    }
                else:
                    return {
                        "hint_type": "length",
                        "message": f"单词长度：{len(session.current_word.word)} 个字母",
                        "data": {"length": len(session.current_word.word)}
                    }
    
    def start_fast_spelling_challenge(self, session_id: str, num_questions: int = 10) -> Dict:
        challenge = FastSpellingChallenge(total_questions=num_questions)
        self.fast_challenges[session_id] = challenge
        
        words = []
        for _ in range(num_questions):
            word = self._get_random_game_word()
            if word:
                words.append({
                    "word": word.word,
                    "definition": word.definition,
                    "pos": word.pos,
                    "scrambled": self._scramble_word(word.word)
                })
        
        challenge.words = words
        challenge.current_index = 0
        
        return self._get_fast_challenge_state(session_id)
    
    def _get_fast_challenge_state(self, session_id: str) -> Dict:
        challenge = self.fast_challenges.get(session_id)
        if not challenge:
            return {"error": "Challenge not found"}
        
        result = {
            "game_type": "fast_spelling",
            "total_questions": challenge.total_questions,
            "current_index": challenge.current_index,
            "score": challenge.score,
            "time_per_question": challenge.time_per_question,
        }
        
        if challenge.current_index < len(challenge.words):
            current_word = challenge.words[challenge.current_index]
            result["current_puzzle"] = {
                "scrambled_letters": current_word["scrambled"],
                "definition": current_word["definition"],
                "pos": current_word["pos"],
                "word_length": len(current_word["word"]),
                "question_number": challenge.current_index + 1
            }
        else:
            result["current_puzzle"] = None
            result["game_over"] = True
            result["final_score"] = challenge.score
            result["accuracy"] = round(challenge.score / (challenge.total_questions * 10) * 100, 1) if challenge.total_questions > 0 else 0
        
        return result
    
    def check_fast_challenge_answer(self, session_id: str, user_answer: str) -> Dict:
        challenge = self.fast_challenges.get(session_id)
        if not challenge:
            return {"error": "Challenge not found"}
        
        if challenge.current_index >= len(challenge.words):
            return {
                "game_over": True,
                "message": "挑战已结束",
                **self._get_fast_challenge_state(session_id)
            }
        
        current_word = challenge.words[challenge.current_index]
        correct_word = current_word["word"]
        user_answer = user_answer.strip().upper()
        
        vocab_word = self.vocab_dict.get(correct_word.lower())
        word_info = None
        if vocab_word:
            word_info = self._get_word_info(vocab_word)
        else:
            word_info = {
                "word": correct_word,
                "definition": current_word["definition"],
                "pos": current_word["pos"],
                "examples": [],
                "years_appeared": [],
                "synonyms": [],
                "antonyms": [],
                "root_analysis": "",
                "frequency": 0
            }
        
        challenge.current_index += 1
        
        if user_answer == correct_word.upper():
            challenge.score += 10
            
            result = {
                "correct": True,
                "message": "正确！+10分",
                "score_gained": 10,
                "word_info": word_info
            }
        else:
            result = {
                "correct": False,
                "message": f"错误。正确答案是 '{correct_word.upper()}'",
                "correct_answer": correct_word.upper(),
                "word_info": word_info
            }
        
        result.update(self._get_fast_challenge_state(session_id))
        return result
    
    def restart_game(self, session_id: str, game_type: str) -> Dict:
        if game_type == "scrambled":
            return self.start_scrambled_game(session_id)
        elif game_type == "fast_spelling":
            return self.start_fast_spelling_challenge(session_id)
        else:
            return {"error": f"Unknown game type: {game_type}"}
