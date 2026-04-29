import re
import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from collections import defaultdict

@dataclass
class VocabularyData:
    word: str
    definition: str
    pos: str = ""
    examples: List[str] = field(default_factory=list)
    synonyms: List[str] = field(default_factory=list)
    antonyms: List[str] = field(default_factory=list)
    root_analysis: str = ""
    frequency: int = 0
    years_appeared: List[int] = field(default_factory=list)

@dataclass
class ExamData:
    year: int
    content: str
    words: List[str] = field(default_factory=list)
    word_freq: Dict[str, int] = field(default_factory=dict)

def parse_definition_line(line: str) -> Optional[Tuple[str, str, str]]:
    line = line.strip()
    if not line:
        return None
    
    match = re.match(r'^([a-zA-Z]+(?:\s+[a-zA-Z]+)*)\s+([a-z]+\.)\s*(.*)$', line)
    if match:
        word = match.group(1).strip().lower()
        pos = match.group(2).strip()
        definition = match.group(3).strip()
        return (word, pos, definition)
    
    match2 = re.match(r'^([a-zA-Z]+(?:\s+[a-zA-Z]+)*)\s+(.*)$', line)
    if match2:
        word = match2.group(1).strip().lower()
        rest = match2.group(2).strip()
        pos_match = re.match(r'^([a-z]+\.)\s*(.*)$', rest)
        if pos_match:
            pos = pos_match.group(1)
            definition = pos_match.group(2)
        else:
            pos = ""
            definition = rest
        return (word, pos, definition)
    
    return None

def load_vocabulary(filepath: str) -> Dict[str, VocabularyData]:
    vocab_dict = {}
    
    if not os.path.exists(filepath):
        return vocab_dict
    
    with open(filepath, 'r', encoding='gbk', errors='ignore') as f:
        for line in f:
            parsed = parse_definition_line(line)
            if parsed:
                word, pos, definition = parsed
                if word and word not in vocab_dict:
                    vocab_dict[word] = VocabularyData(
                        word=word,
                        definition=definition,
                        pos=pos
                    )
    
    return vocab_dict

def load_exam_data(data_dir: str) -> List[ExamData]:
    exam_data_list = []
    
    if not os.path.exists(data_dir):
        return exam_data_list
    
    for i in range(33):
        filename = os.path.join(data_dir, f"{i}.txt")
        if os.path.exists(filename):
            year = 1980 + i
            with open(filename, 'r', encoding='gbk', errors='ignore') as f:
                content = f.read()
            
            words = re.findall(r'[a-zA-Z]+', content.lower())
            word_freq = defaultdict(int)
            for word in words:
                word_freq[word] += 1
            
            exam_data = ExamData(
                year=year,
                content=content,
                words=list(set(words)),
                word_freq=dict(word_freq)
            )
            exam_data_list.append(exam_data)
    
    return exam_data_list

def get_word_examples(word: str, exam_data_list: List[ExamData]) -> List[Tuple[int, str]]:
    examples = []
    word_lower = word.lower()
    
    for exam in exam_data_list:
        sentences = re.split(r'[。！？.!?]', exam.content)
        for sentence in sentences:
            if re.search(r'\b' + re.escape(word_lower) + r'\b', sentence.lower()):
                sentence = sentence.strip()
                if sentence and len(sentence) > 10:
                    examples.append((exam.year, sentence))
                    if len(examples) >= 5:
                        return examples
    
    return examples

def build_synonym_antonym_dict() -> Dict[str, Tuple[List[str], List[str]]]:
    base_synonyms = {
        "big": (["large", "huge", "giant", "vast", "enormous"], ["small", "tiny", "little", "miniature"]),
        "small": (["tiny", "little", "miniature", "petite"], ["big", "large", "huge", "enormous"]),
        "good": (["great", "excellent", "wonderful", "fine", "superb"], ["bad", "poor", "terrible", "awful"]),
        "bad": (["poor", "terrible", "awful", "horrible"], ["good", "excellent", "wonderful", "superb"]),
        "happy": (["glad", "pleased", "joyful", "delighted", "cheerful"], ["sad", "unhappy", "miserable", "depressed"]),
        "sad": (["unhappy", "miserable", "depressed", "gloomy"], ["happy", "glad", "pleased", "joyful"]),
        "fast": (["quick", "rapid", "swift", "speedy"], ["slow", "sluggish", "leisurely"]),
        "slow": (["sluggish", "leisurely", "gradual"], ["fast", "quick", "rapid", "swift"]),
        "new": (["fresh", "recent", "modern", "novel"], ["old", "ancient", "traditional"]),
        "old": (["ancient", "traditional", "aged", "vintage"], ["new", "fresh", "recent", "modern"]),
        "beautiful": (["pretty", "attractive", "gorgeous", "lovely", "handsome"], ["ugly", "unattractive", "hideous"]),
        "ugly": (["unattractive", "hideous", "unsightly"], ["beautiful", "pretty", "attractive", "gorgeous"]),
        "strong": (["powerful", "muscular", "robust", "vigorous"], ["weak", "frail", "fragile", "feeble"]),
        "weak": (["frail", "fragile", "feeble", "delicate"], ["strong", "powerful", "muscular", "robust"]),
        "high": (["tall", "elevated", "lofty"], ["low", "short", "flat"]),
        "low": (["short", "flat", "shallow"], ["high", "tall", "elevated", "lofty"]),
        "right": (["correct", "accurate", "proper", "appropriate"], ["wrong", "incorrect", "improper"]),
        "wrong": (["incorrect", "improper", "false", "mistaken"], ["right", "correct", "accurate", "proper"]),
        "true": (["real", "genuine", "authentic", "actual"], ["false", "untrue", "fake", "artificial"]),
        "false": (["untrue", "fake", "artificial", "counterfeit"], ["true", "real", "genuine", "authentic"]),
        "many": (["numerous", "plenty", "abundant", "multiple"], ["few", "little", "scarce"]),
        "few": (["little", "scarce", "sparse"], ["many", "numerous", "plenty", "abundant"]),
        "much": (["a lot", "plenty", "abundant", "considerable"], ["little", "few", "scarce"]),
        "little": (["few", "tiny", "small", "slight"], ["much", "many", "a lot", "plenty"]),
        "easy": (["simple", "effortless", "straightforward", "uncomplicated"], ["difficult", "hard", "tough", "complicated"]),
        "difficult": (["hard", "tough", "complicated", "complex"], ["easy", "simple", "effortless", "straightforward"]),
        "love": (["adore", "cherish", "treasure", "worship"], ["hate", "detest", "loathe", "despise"]),
        "hate": (["detest", "loathe", "despise", "abhor"], ["love", "adore", "cherish", "treasure"]),
        "begin": (["start", "commence", "initiate", "launch"], ["end", "finish", "complete", "terminate"]),
        "start": (["begin", "commence", "initiate", "launch"], ["end", "finish", "complete", "terminate"]),
        "end": (["finish", "complete", "terminate", "conclude"], ["begin", "start", "commence", "initiate"]),
        "finish": (["end", "complete", "terminate", "conclude"], ["begin", "start", "commence", "initiate"]),
        "increase": (["grow", "rise", "expand", "soar"], ["decrease", "reduce", "decline", "shrink"]),
        "decrease": (["reduce", "decline", "shrink", "diminish"], ["increase", "grow", "rise", "expand"]),
        "go": (["leave", "depart", "move", "proceed"], ["come", "arrive", "stay", "remain"]),
        "come": (["arrive", "appear", "approach"], ["go", "leave", "depart", "move"]),
        "give": (["offer", "present", "provide", "donate"], ["take", "receive", "accept", "get"]),
        "take": (["get", "obtain", "acquire", "receive"], ["give", "offer", "present", "provide"]),
        "make": (["create", "produce", "build", "construct"], ["break", "destroy", "ruin", "demolish"]),
        "create": (["make", "produce", "build", "construct"], ["break", "destroy", "ruin", "demolish"]),
        "destroy": (["break", "ruin", "demolish", "wreck"], ["create", "make", "produce", "build"]),
        "buy": (["purchase", "acquire", "get"], ["sell", "market", "vend"]),
        "sell": (["market", "vend", "trade"], ["buy", "purchase", "acquire"]),
        "open": (["unlock", "unfold", "reveal"], ["close", "shut", "lock"]),
        "close": (["shut", "lock", "seal"], ["open", "unlock", "unfold"]),
        "enter": (["access", "join", "participate"], ["exit", "leave", "depart"]),
        "exit": (["leave", "depart", "withdraw"], ["enter", "access", "join"]),
        "push": (["shove", "press", "force"], ["pull", "drag", "attract"]),
        "pull": (["drag", "attract", "tug"], ["push", "shove", "press"]),
        "save": (["rescue", "preserve", "protect"], ["waste", "lose", "spend"]),
        "waste": (["lose", "spend", "squander"], ["save", "rescue", "preserve"]),
        "win": (["succeed", "triumph", "prevail"], ["lose", "fail", "defeat"]),
        "lose": (["fail", "defeat", "forfeit"], ["win", "succeed", "triumph"]),
        "find": (["discover", "locate", "uncover"], ["lose", "misplace", "hide"]),
        "discover": (["find", "locate", "uncover", "reveal"], ["lose", "misplace", "hide"]),
        "keep": (["maintain", "preserve", "hold"], ["lose", "give", "away"]),
        "maintain": (["keep", "preserve", "hold", "sustain"], ["lose", "give", "away"]),
        "help": (["assist", "aid", "support", "facilitate"], ["hinder", "obstruct", "prevent", "impede"]),
        "assist": (["help", "aid", "support", "facilitate"], ["hinder", "obstruct", "prevent", "impede"]),
        "learn": (["study", "acquire", "master", "grasp"], ["teach", "instruct", "educate", "guide"]),
        "study": (["learn", "acquire", "master", "grasp"], ["teach", "instruct", "educate", "guide"]),
        "teach": (["instruct", "educate", "guide", "train"], ["learn", "study", "acquire", "master"]),
        "instruct": (["teach", "educate", "guide", "train"], ["learn", "study", "acquire", "master"]),
        "know": (["understand", "comprehend", "realize", "recognize"], ["ignore", "neglect", "overlook"]),
        "understand": (["know", "comprehend", "realize", "grasp"], ["ignore", "neglect", "overlook", "misunderstand"]),
        "think": (["believe", "consider", "ponder", "contemplate"], ["know", "understand", "realize"]),
        "believe": (["think", "consider", "assume", "suppose"], ["doubt", "question", "disbelieve"]),
        "want": (["desire", "wish", "hope", "crave"], ["have", "possess", "own", "hold"]),
        "need": (["require", "demand", "must", "want"], ["have", "possess", "own", "hold"]),
        "like": (["enjoy", "prefer", "favor", "appreciate"], ["dislike", "hate", "detest", "loathe"]),
        "enjoy": (["like", "prefer", "favor", "appreciate"], ["dislike", "hate", "detest", "loathe"]),
        "feel": (["sense", "perceive", "experience", "detect"], ["ignore", "neglect", "overlook"]),
        "sense": (["feel", "perceive", "detect", "notice"], ["ignore", "neglect", "overlook"]),
        "try": (["attempt", "endeavor", "strive", "effort"], ["succeed", "achieve", "accomplish"]),
        "attempt": (["try", "endeavor", "strive", "venture"], ["succeed", "achieve", "accomplish"]),
        "use": (["utilize", "employ", "apply", "make use of"], ["waste", "abuse", "misuse"]),
        "utilize": (["use", "employ", "apply", "utilize"], ["waste", "abuse", "misuse"]),
        "look": (["see", "watch", "observe", "gaze"], ["ignore", "neglect", "overlook"]),
        "see": (["look", "watch", "observe", "notice"], ["ignore", "neglect", "overlook"]),
        "hear": (["listen", "perceive", "detect", "catch"], ["ignore", "neglect", "overlook"]),
        "listen": (["hear", "attend", "heed", "pay attention"], ["ignore", "neglect", "overlook"]),
        "work": (["labor", "toil", "function", "operate"], ["rest", "relax", "leisure", "idle"]),
        "play": (["game", "sport", "drama", "act"], ["work", "labor", "toil", "function"]),
        "live": (["exist", "survive", "reside", "inhabit"], ["die", "expire", "perish", "pass away"]),
        "exist": (["live", "survive", "be", "subsist"], ["die", "expire", "perish", "cease"]),
        "die": (["expire", "perish", "decease", "pass away"], ["live", "exist", "survive", "reside"]),
        "walk": (["step", "stroll", "march", "stride"], ["run", "jog", "sprint", "race"]),
        "run": (["jog", "sprint", "race", "dash"], ["walk", "step", "stroll", "march"]),
        "move": (["shift", "transfer", "relocate", "advance"], ["stay", "remain", "stop", "halt"]),
        "shift": (["move", "transfer", "relocate", "change"], ["stay", "remain", "stop", "halt"]),
        "change": (["alter", "modify", "transform", "vary"], ["stay", "remain", "maintain", "preserve"]),
        "alter": (["change", "modify", "transform", "vary"], ["stay", "remain", "maintain", "preserve"]),
        "turn": (["rotate", "spin", "swing", "twist"], ["stay", "remain", "stop", "halt"]),
        "rotate": (["turn", "spin", "revolve", "swirl"], ["stay", "remain", "stop", "halt"]),
        "show": (["display", "demonstrate", "reveal", "present"], ["hide", "conceal", "mask", "cover"]),
        "display": (["show", "demonstrate", "reveal", "present"], ["hide", "conceal", "mask", "cover"]),
        "tell": (["say", "speak", "inform", "notify"], ["ask", "question", "inquire", "request"]),
        "say": (["tell", "speak", "state", "declare"], ["ask", "question", "inquire", "request"]),
        "speak": (["say", "tell", "talk", "utter"], ["listen", "hear", "be silent"]),
        "talk": (["speak", "say", "tell", "chat"], ["listen", "hear", "be silent"]),
        "call": (["shout", "yell", "summon", "telephone"], ["answer", "respond", "reply"]),
        "shout": (["call", "yell", "scream", "roar"], ["whisper", "murmur", "mutter"]),
        "ask": (["question", "inquire", "request", "demand"], ["answer", "respond", "reply", "tell"]),
        "question": (["ask", "inquire", "interrogate", "query"], ["answer", "respond", "reply", "tell"]),
        "answer": (["respond", "reply", "resolve", "explain"], ["ask", "question", "inquire", "request"]),
        "reply": (["answer", "respond", "retort", "return"], ["ask", "question", "inquire", "request"]),
        "read": (["peruse", "scan", "study", "browse"], ["write", "compose", "author", "create"]),
        "write": (["compose", "author", "create", "pen"], ["read", "peruse", "scan", "study"]),
        "get": (["obtain", "acquire", "receive", "gain"], ["lose", "give", "away", "surrender"]),
        "obtain": (["get", "acquire", "receive", "gain"], ["lose", "give", "away", "surrender"]),
        "become": (["become", "grow", "turn", "develop"], ["remain", "stay", "continue", "persist"]),
        "grow": (["increase", "expand", "develop", "mature"], ["decrease", "shrink", "diminish", "decline"]),
        "leave": (["depart", "exit", "go", "withdraw"], ["arrive", "enter", "stay", "remain"]),
        "depart": (["leave", "exit", "go", "withdraw"], ["arrive", "enter", "stay", "remain"]),
        "send": (["dispatch", "mail", "ship", "transmit"], ["receive", "get", "obtain", "collect"]),
        "mail": (["send", "post", "ship", "dispatch"], ["receive", "get", "obtain", "collect"]),
        "bring": (["carry", "fetch", "take", "deliver"], ["send", "away", "remove", "take away"]),
        "carry": (["bring", "transport", "bear", "convey"], ["send", "away", "remove", "take away"]),
        "meet": (["encounter", "gather", "assemble", "join"], ["part", "separate", "divide", "split"]),
        "encounter": (["meet", "face", "confront", "experience"], ["part", "separate", "divide", "split"]),
        "happen": (["occur", "take place", "transpire", "befall"], ["prevent", "avoid", "stop"]),
        "occur": (["happen", "take place", "transpire", "materialize"], ["prevent", "avoid", "stop"]),
        "seem": (["appear", "look", "sound", "feel"], ["be", "actually", "really", "truly"]),
        "appear": (["seem", "look", "emerge", "surface"], ["disappear", "vanish", "fade", "leave"]),
        "let": (["allow", "permit", "enable", "authorize"], ["forbid", "prohibit", "prevent", "deny"]),
        "allow": (["let", "permit", "enable", "authorize"], ["forbid", "prohibit", "prevent", "deny"]),
        "put": (["place", "set", "lay", "position"], ["remove", "take", "away", "withdraw"]),
        "place": (["put", "set", "lay", "position"], ["remove", "take", "away", "withdraw"]),
        "keep": (["maintain", "preserve", "hold", "retain"], ["lose", "give", "away", "release"]),
        "hold": (["keep", "grasp", "clutch", "embrace"], ["release", "let go", "drop", "abandon"]),
        "mean": (["signify", "imply", "indicate", "suggest"], ["be meaningless", "lack meaning"]),
        "signify": (["mean", "imply", "indicate", "represent"], ["be meaningless", "lack meaning"]),
        "set": (["put", "place", "lay", "position"], ["remove", "take", "away", "withdraw"]),
        "lay": (["put", "place", "set", "position"], ["remove", "take", "away", "withdraw"]),
        "stand": (["rise", "be upright", "endure", "tolerate"], ["sit", "lie", "kneel", "bend"]),
        "rise": (["stand", "ascend", "soar", "increase"], ["fall", "descend", "sink", "decrease"]),
        "pay": (["compensate", "remunerate", "settle", "defray"], ["receive", "collect", "obtain", "get"]),
        "compensate": (["pay", "remunerate", "reimburse", "reward"], ["receive", "collect", "obtain", "get"]),
        "meet": (["encounter", "gather", "assemble", "join"], ["part", "separate", "divide", "split"]),
    }
    return base_synonyms

def get_root_analysis(word: str) -> str:
    root_patterns = {
        "un-": "表示否定，如：unhappy（不快乐）, unknown（未知）",
        "re-": "表示再次、回，如：return（返回）, review（复习）",
        "in-": "表示进入、在内，如：inside（里面）, input（输入）",
        "im-": "表示进入、在内（用于b,m,p前），如：import（进口）, impossible（不可能）",
        "dis-": "表示分离、否定，如：disappear（消失）, disagree（不同意）",
        "pre-": "表示在...之前，如：preview（预览）, prepare（准备）",
        "post-": "表示在...之后，如：postpone（推迟）, postgraduate（研究生）",
        "ex-": "表示向外、前任，如：exit（出口）, export（出口）",
        "inter-": "表示在...之间、相互，如：international（国际的）, interact（互动）",
        "trans-": "表示跨越、转变，如：transport（运输）, transform（转变）",
        "sub-": "表示在...下面、次要，如：subway（地铁）, subtitle（副标题）",
        "super-": "表示超过、超级，如：supermarket（超市）, superior（上级）",
        "anti-": "表示反对、对抗，如：antibiotic（抗生素）, antivirus（抗病毒）",
        "auto-": "表示自己、自动，如：automatic（自动的）, automobile（汽车）",
        "bi-": "表示二、双，如：bicycle（自行车）, bilingual（双语的）",
        "co-": "表示共同、一起，如：cooperate（合作）, coordinate（协调）",
        "com-": "表示共同、一起，如：combine（结合）, communicate（交流）",
        "con-": "表示共同、一起，如：connect（连接）, conference（会议）",
        "contra-": "表示反对、相反，如：contradict（矛盾）, contrast（对比）",
        "counter-": "表示反对、相反，如：counteract（抵消）, counterfeit（伪造）",
        "de-": "表示向下、除去，如：decrease（减少）, decode（解码）",
        "dia-": "表示通过、横过，如：diameter（直径）, dialogue（对话）",
        "en-": "表示使成为、放入，如：enable（使能够）, encourage（鼓励）",
        "fore-": "表示前面、预先，如：forehead（前额）, forecast（预测）",
        "il-": "表示否定（用于l前），如：illegal（非法的）, illogical（不合逻辑的）",
        "im-": "表示否定（用于b,m,p前），如：impossible（不可能的）, impolite（不礼貌的）",
        "in-": "表示否定，如：inactive（不活跃的）, incorrect（不正确的）",
        "ir-": "表示否定（用于r前），如：irregular（不规则的）, irrelevant（不相关的）",
        "macro-": "表示大、宏观，如：macroscopic（宏观的）, macroeconomics（宏观经济学）",
        "micro-": "表示小、微，如：microscope（显微镜）, microwave（微波）",
        "mid-": "表示中间，如：midnight（午夜）, midday（中午）",
        "mis-": "表示错误、坏，如：mistake（错误）, misunderstand（误解）",
        "mono-": "表示单一，如：monopoly（垄断）, monologue（独白）",
        "multi-": "表示多，如：multiply（乘）, multicultural（多元文化的）",
        "non-": "表示非、不，如：nonstop（不停的）, nonviolent（非暴力的）",
        "out-": "表示向外、超过，如：outside（外面）, outstanding（杰出的）",
        "over-": "表示过度、在...之上，如：overcome（克服）, overeat（吃得过多）",
        "poly-": "表示多，如：polygon（多边形）, polytechnic（多种工艺的）",
        "post-": "表示在...之后，如：postwar（战后的）, postpone（推迟）",
        "pre-": "表示在...之前，如：preview（预习）, predict（预测）",
        "pro-": "表示向前、支持，如：progress（进步）, promote（促进）",
        "semi-": "表示半，如：semicircle（半圆）, semifinal（半决赛）",
        "sub-": "表示在...下面、低于，如：submarine（潜艇）, subtract（减去）",
        "super-": "表示超过、在...之上，如：superior（优越的）, supernatural（超自然的）",
        "syn-": "表示共同、相同，如：synthesis（合成）, synonym（同义词）",
        "sym-": "表示共同、相同（用于b,m,p前），如：sympathy（同情）, symbol（符号）",
        "tele-": "表示远的，如：telephone（电话）, television（电视）",
        "trans-": "表示跨越、转变，如：transport（运输）, translate（翻译）",
        "tri-": "表示三，如：triangle（三角形）, trilogy（三部曲）",
        "ultra-": "表示极端、超过，如：ultraviolet（紫外线的）, ultrasonic（超声波的）",
        "un-": "表示否定，如：unhappy（不快乐的）, unknown（未知的）",
        "under-": "表示在...下面、低于，如：underground（地下的）, understand（理解）",
        "uni-": "表示单一，如：uniform（制服）, universe（宇宙）",
        "up-": "表示向上，如：update（更新）, upgrade（升级）",
        "-able": "表示能够...的，如：readable（可读的）, usable（可用的）",
        "-ible": "表示能够...的，如：possible（可能的）, visible（可见的）",
        "-al": "表示有...性质的，如：natural（自然的）, personal（个人的）",
        "-an": "表示...地方的人，如：American（美国人）, African（非洲人）",
        "-ance": "表示性质、状态，如：importance（重要性）, appearance（外观）",
        "-ence": "表示性质、状态，如：difference（不同）, confidence（信心）",
        "-ant": "表示...的人/物，如：assistant（助手）, servant（仆人）",
        "-ent": "表示...的人/物，如：student（学生）, president（总统）",
        "-ary": "表示与...有关的，如：ordinary（普通的）, necessary（必要的）",
        "-ate": "表示使成为，如：activate（激活）, create（创造）",
        "-ation": "表示行为、过程，如：creation（创造）, education（教育）",
        "-dom": "表示性质、领域，如：freedom（自由）, wisdom（智慧）",
        "-ed": "表示过去式、过去分词，如：walked（走了）, talked（说了）",
        "-en": "表示使成为，如：weaken（减弱）, strengthen（加强）",
        "-ence": "表示性质、状态，如：difference（差异）, existence（存在）",
        "-er": "表示做...的人，如：teacher（老师）, worker（工人）",
        "-or": "表示做...的人，如：actor（演员）, visitor（访客）",
        "-ery": "表示场所、行为，如：bakery（面包店）, bravery（勇敢）",
        "-ess": "表示女性，如：actress（女演员）, waitress（女服务员）",
        "-ful": "表示充满...的，如：helpful（有帮助的）, beautiful（美丽的）",
        "-fy": "表示使成为，如：simplify（简化）, beautify（美化）",
        "-hood": "表示时期、状态，如：childhood（童年）, brotherhood（兄弟情谊）",
        "-ia": "表示疾病、名称，如：pneumonia（肺炎）, Australia（澳大利亚）",
        "-ian": "表示...的人，如：musician（音乐家）, historian（历史学家）",
        "-ible": "表示能够...的，如：possible（可能的）, flexible（灵活的）",
        "-ic": "表示有...性质的，如：historic（有历史意义的）, basic（基本的）",
        "-ical": "表示与...有关的，如：historical（历史的）, political（政治的）",
        "-ice": "表示性质、状态，如：service（服务）, justice（正义）",
        "-ics": "表示学科，如：physics（物理学）, politics（政治学）",
        "-ing": "表示现在分词、动名词，如：working（工作）, reading（阅读）",
        "-ion": "表示行为、状态，如：action（行动）, decision（决定）",
        "-ish": "表示有些...的，如：greenish（带绿色的）, childish（孩子气的）",
        "-ism": "表示主义、学说，如：socialism（社会主义）, capitalism（资本主义）",
        "-ist": "表示...主义者，如：socialist（社会主义者）, artist（艺术家）",
        "-ity": "表示性质、状态，如：ability（能力）, reality（现实）",
        "-ive": "表示有...性质的，如：active（活跃的）, creative（有创造力的）",
        "-ize": "表示使成为，如：realize（实现）, organize（组织）",
        "-less": "表示没有...的，如：helpless（无助的）, homeless（无家可归的）",
        "-ly": "表示以...方式，如：quickly（快速地）, slowly（缓慢地）",
        "-ment": "表示行为、结果，如：development（发展）, movement（运动）",
        "-ness": "表示性质、状态，如：happiness（幸福）, sadness（悲伤）",
        "-or": "表示...的人/物，如：actor（演员）, elevator（电梯）",
        "-ous": "表示充满...的，如：dangerous（危险的）, famous（著名的）",
        "-ship": "表示状态、身份，如：friendship（友谊）, leadership（领导力）",
        "-sion": "表示行为、状态，如：discussion（讨论）, expression（表达）",
        "-tion": "表示行为、状态，如：action（行动）, attention（注意）",
        "-ture": "表示行为、结果，如：nature（自然）, picture（图画）",
        "-ty": "表示性质、状态，如：safety（安全）, beauty（美丽）",
        "-ward": "表示方向，如：forward（向前）, backward（向后）",
        "-wise": "表示方式、方向，如：likewise（同样地）, otherwise（否则）",
        "-y": "表示充满...的，如：happy（快乐的）, sunny（阳光充足的）",
    }
    
    for prefix, explanation in root_patterns.items():
        if prefix.endswith("-"):
            if word.startswith(prefix[:-1]):
                return explanation
        elif prefix.startswith("-"):
            if word.endswith(prefix[1:]):
                return explanation
        else:
            if prefix in word:
                return explanation
    
    return f"{word} 暂无词根词缀分析，建议查询词典了解详细词源。"
