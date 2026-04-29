import os
import uuid
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

from .data_loader import load_vocabulary, load_exam_data
from .word_service import WordService
from .game_service import GameService
from .test_service import TestService
from .exam_service import ExamService

app = FastAPI(
    title="考研英语真题词汇学习系统",
    description="一个基于考研英语真题的词汇学习和练习系统",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
VOCAB_FILE = os.path.join(DATA_DIR, "5495大纲词汇.txt")

vocab_dict = load_vocabulary(VOCAB_FILE)
exam_data_list = load_exam_data(DATA_DIR)

word_service = WordService(vocab_dict, exam_data_list)
game_service = GameService(vocab_dict, exam_data_list)
test_service = TestService(vocab_dict, exam_data_list)
exam_service = ExamService(vocab_dict, exam_data_list)

class CheckAnswerRequest(BaseModel):
    session_id: str
    answer: str

class SubmitAnswerRequest(BaseModel):
    session_id: str
    selected_index: int

class StartExamRequest(BaseModel):
    years: Optional[List[int]] = None
    exam_types: Optional[List[str]] = None
    num_questions: int = 10

@app.get("/api/health")
async def health_check():
    return {"status": "ok", "message": "系统运行正常"}

@app.get("/api/stats")
async def get_stats():
    return {
        "vocabulary_count": len(vocab_dict),
        "exam_years_count": len(exam_data_list),
        "start_year": exam_data_list[0].year if exam_data_list else None,
        "end_year": exam_data_list[-1].year if exam_data_list else None
    }

@app.post("/api/study/start")
async def start_study():
    session_id = str(uuid.uuid4())
    result = word_service.start_study_session(session_id)
    result["session_id"] = session_id
    return result

@app.post("/api/study/check")
async def check_answer(request: CheckAnswerRequest):
    result = word_service.check_answer(request.session_id, request.answer)
    return result

@app.post("/api/study/skip")
async def skip_word(session_id: str):
    result = word_service.skip_word(session_id)
    return result

@app.get("/api/word/{word}")
async def get_word_detail(word: str):
    result = word_service.get_word_detail(word)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result

@app.post("/api/game/scrambled/start")
async def start_scrambled_game():
    session_id = str(uuid.uuid4())
    result = game_service.start_scrambled_game(session_id)
    result["session_id"] = session_id
    return result

@app.post("/api/game/scrambled/check")
async def check_scrambled_answer(request: CheckAnswerRequest):
    result = game_service.check_scrambled_answer(request.session_id, request.answer)
    return result

@app.post("/api/game/scrambled/hint")
async def get_scrambled_hint(session_id: str):
    result = game_service.get_scrambled_hint(session_id)
    return result

@app.post("/api/game/fast/start")
async def start_fast_game(num_questions: int = 10):
    session_id = str(uuid.uuid4())
    result = game_service.start_fast_spelling_challenge(session_id, num_questions)
    result["session_id"] = session_id
    return result

@app.post("/api/game/fast/check")
async def check_fast_answer(request: CheckAnswerRequest):
    result = game_service.check_fast_challenge_answer(request.session_id, request.answer)
    return result

@app.post("/api/test/level/start")
async def start_level_test(num_questions: int = 20):
    session_id = str(uuid.uuid4())
    result = test_service.start_level_test(session_id, num_questions)
    result["session_id"] = session_id
    return result

@app.post("/api/test/level/submit")
async def submit_level_answer(request: SubmitAnswerRequest):
    result = test_service.submit_answer(request.session_id, request.selected_index)
    return result

@app.get("/api/exam/years")
async def get_exam_years():
    return exam_service.get_available_years()

@app.get("/api/exam/types")
async def get_exam_types():
    return exam_service.get_available_types()

@app.post("/api/exam/test/start")
async def start_exam_test(request: StartExamRequest):
    session_id = str(uuid.uuid4())
    result = exam_service.start_exam_test(
        session_id,
        request.years,
        request.exam_types,
        request.num_questions
    )
    result["session_id"] = session_id
    return result

@app.post("/api/exam/test/submit")
async def submit_exam_answer(request: SubmitAnswerRequest):
    result = exam_service.submit_exam_answer(request.session_id, request.selected_index)
    return result

@app.get("/api/exam/high-frequency")
async def get_high_frequency_words(years: str = None, top_n: int = 20):
    year_list = None
    if years:
        year_list = [int(y.strip()) for y in years.split(",")]
    return exam_service.get_high_frequency_words(year_list, top_n)

@app.get("/", response_class=HTMLResponse)
async def get_index():
    html_path = os.path.join(os.path.dirname(__file__), "static", "index.html")
    if os.path.exists(html_path):
        with open(html_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read(), status_code=200)
    return HTMLResponse(
        content="<html><body><h1>考研英语真题词汇学习系统</h1><p>前端页面加载中...</p></body></html>",
        status_code=200
    )

static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
