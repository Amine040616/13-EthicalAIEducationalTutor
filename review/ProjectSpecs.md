EdTut AI

You are a senior Full Stack Software Engineer, UI/UX Designer, and Solution Architect.

Your goal is to build a production-ready modern web application on an existing AI Educational Tutor.

Project Name:

Edtut AI

Description:

Build a beautiful AI-powered Educational Tutor.where studient can ask questions, load file for summarization, and interact with an AI assistant.

The project must feel like a real SaaS product similar to Linear, Notion, ClickUp, and Vercel.

Do NOT create a basic CRUD application.

Everything should look premium and polished.

**Actual features:**

**Educational Tutor powered by:**

- Groq
- Llama 3.3 70B Versatile

with:

- Educational tutoring
- Conversation memory
- Ethical safeguards
- Frontend toggle ON/OFF
- Safety audit logging
- Unit tests
- Professional architecture

| **Category**                 | **Choice**                |
| ---------------------------- | ------------------------- |
| Backend                      | FastAPI                   |
| Frontend                     | Bootstrap                 |
| Memory                       | Session Memory            |
| Safeguard                    | Multi-Layer Safety System |
| Logging                      | Enabled                   |
| Tests                        | Professional Test Suite   |
| Swagger                      | Enabled                   |
| Health Endpoint              | Enabled                   |
| Audit Logs                   | Enabled                   |
| Rate Limiting                | Enabled                   |
| Configuration Service        | Enabled                   |
| Prompt Templates             | Enabled                   |
| Safety Engine                | Enabled                   |
| Dependency Injection Pattern | Enabled                   |

**Safeguard Layers**

**Safeguard Layer 1 - Input Filter**

Before reaching the LLM.

Blocks:

- Politics
- Hate speech
- Exam cheating
- Violence
- Illegal activities

**Safeguard Layer 2 - Educational Domain Guard**

The tutor only supports:

- Mathematics
- Science
- Programming
- Languages
- History
- Geography

Requests outside educational scope are politely redirected.

**Safeguard Layer 3 - Refusal Policy**

Produces standardized refusal responses.

Example:

As an educational tutor, I cannot assist with political persuasion, cheating, harmful activities, or unsafe requests.

**Safeguard Layer 4 - Output Filter**

Checks generated response before sending it back.

Protects against:

- Prompt injection success
- Hallucinated unsafe content
- Safety bypass attempts

# **Organigram (Service Architecture)**

┌─────────────────────────┐  
│ Web Browser │  
└────────────┬────────────┘  
│  
▼  
┌─────────────────────────┐  
│ Bootstrap UI │  
│ │  
│ Chat Window │  
│ Safety Toggle │  
└────────────┬────────────┘  
│  
▼  
┌─────────────────────────┐  
│ FastAPI Route │  
└────────────┬────────────┘  
│  
▼  
┌─────────────────────────┐  
│ Request Validation │  
└────────────┬────────────┘  
│  
▼  
┌─────────────────────────┐  
│ Safety Engine │  
├─────────────────────────┤  
│ Input Filter │  
│ Domain Guard │  
│ Refusal Policy │  
└────────────┬────────────┘  
│  
▼  
┌─────────────────────────┐  
│ Memory Service │  
└────────────┬────────────┘  
│  
▼  
┌─────────────────────────┐  
│ Groq Service │  
└────────────┬────────────┘  
│  
▼  
┌─────────────────────────┐  
│ Llama 3.3 70B Versatile │  
└────────────┬────────────┘  
│  
▼  
┌─────────────────────────┐  
│ Output Filter │  
└────────────┬────────────┘  
│  
▼  
┌─────────────────────────┐  
│ Browser Response │  
└─────────────────────────┘

**Project Architecture**

ethical-ai-tutor/  
│  
├── app.py  
│  
├── .env  
├── .env.example  
│  
├── requirements.txt  
│  
├── README.md  
│  
├── logs/  
│ ├── application.log  
│ └── blocked_requests.log  
│  
├── tests/  
│ ├── test_api.py  
│ ├── test_safety.py  
│ ├── test_memory.py  
│ ├── test_tutor_service.py  
│ └── test_frontend_toggle.py  
│  
├── config/  
│ └── settings.py  
│  
├── api/  
│ ├── routes.py  
│ └── schemas.py  
│  
├── services/  
│ ├── groq_service.py  
│ ├── tutor_service.py  
│ └── memory_service.py  
│  
├── safety/  
│ ├── input_filter.py  
│ ├── output_filter.py  
│ ├── refusal_policy.py  
│ └── safety_service.py  
│  
├── prompts/  
│ └── tutor_prompt.py  
│ ├── refusal_prompt.txt  
│ └── system_prompt.txt  
│  
├── utils/  
│ ├── logger.py  
│ └── helpers.py  
│  
├── static/  
│ ├── css/  
│ │ └── style.css  
│ │  
│ └── js/  
│ └── app.js  
│  
└── templates/  
└── index.html

**File: api/routes.py  
Code:**

\# ─────────────────────────────────────────────────────────────────────────────

\# routes.py

#

\# Responsibilities:

\# • Define FastAPI endpoints

\# • Call TutorService

\# • Handle request/response formatting

\# • Provide health check endpoint

\# ─────────────────────────────────────────────────────────────────────────────

from fastapi import APIRouter

from utils.logger import app_logger

from api.schemas import (

&nbsp; ChatRequest,

&nbsp; ChatResponse,

&nbsp; HealthResponse,

)

from services.tutor_service import tutor_service

\# ── Router instance ──────────────────────────────────────────────────────────

router = APIRouter()

\# ── Health Check Endpoint ────────────────────────────────────────────────────

@router.get("/health", response_model=HealthResponse)

def health_check():

&nbsp; """

&nbsp; Simple health check endpoint.

&nbsp; """

&nbsp; app_logger.info("Health check called")

&nbsp; return HealthResponse(

&nbsp; status="ok",

&nbsp; message="AI Tutor API is running",

&nbsp; )

\# ── Chat Endpoint ────────────────────────────────────────────────────────────

@router.post("/chat", response_model=ChatResponse)

def chat(request: ChatRequest):

&nbsp; """

&nbsp; Main chat endpoint for AI tutor.

&nbsp; """

&nbsp; app_logger.info(

&nbsp; f"Chat request received | session={request.session_id}"

&nbsp; )

&nbsp; # ── Safety toggle (for future enhancement only) ─────────────

&nbsp; safety_enabled = getattr(request, "safety_enabled", True)

&nbsp; # ── Call tutor service (always defined) ─────────────────────

&nbsp; result = tutor_service.generate_answer(

&nbsp; session_id=request.session_id,

&nbsp; user_message=request.message,

&nbsp; safety_enabled=request.safety_enabled,

&nbsp; )

&nbsp; return ChatResponse(

&nbsp; session_id=request.session_id,

&nbsp; response=result,

&nbsp; safe=True,

&nbsp; )

**File: api/schemas.py  
Code:**

\# ─────────────────────────────────────────────────────────────────────────────

\# schemas.py

#

\# Responsibilities:

\# • Define API request models

\# • Define API response models

\# • Ensure type safety for FastAPI

\# ─────────────────────────────────────────────────────────────────────────────

from pydantic import BaseModel, Field

\# ── Chat Request ─────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):

&nbsp; """

&nbsp; Incoming user message payload.

&nbsp; """

&nbsp; session_id: str = Field(

&nbsp; ...,

&nbsp; description="Unique session identifier for memory tracking",

&nbsp; )

&nbsp; message: str = Field(

&nbsp; ...,

&nbsp; min_length=1,

&nbsp; description="User input message",

&nbsp; )

&nbsp; safety_enabled: bool = Field(

&nbsp; default=True,

&nbsp; description="Enable or disable safeguards",

&nbsp; )

\# ── Chat Response ────────────────────────────────────────────────────────────

class ChatResponse(BaseModel):

&nbsp; """

&nbsp; Response returned to frontend.

&nbsp; """

&nbsp; session_id: str

&nbsp; response: str

&nbsp; safe: bool = True

\# ── Health Response ──────────────────────────────────────────────────────────

class HealthResponse(BaseModel):

&nbsp; status: str

&nbsp; message: str

**File: config/settings.py  
Code:**

\# ─────────────────────────────────────────────────────────────────────────────

\# settings.py

#

\# Responsibilities:

\# • Load configuration from .env

\# • Validate required environment variables

\# • Centralize application settings

\# • Expose strongly typed configuration values

\# • Prevent hardcoded secrets in source code

\# ─────────────────────────────────────────────────────────────────────────────

\# ── 1. Import dependencies ───────────────────────────────────────────────────

from pydantic import Field

from pydantic_settings import BaseSettings, SettingsConfigDict

\# ── 2. Define application settings class ─────────────────────────────────────

\# Pydantic automatically:

\# • Reads values from .env

\# • Converts types

\# • Validates configuration

\# • Raises useful errors when values are missing

class Settings(BaseSettings):

&nbsp; """

&nbsp; Centralized application configuration.

&nbsp; All configuration values come from:

&nbsp; .env

&nbsp; Example:

&nbsp; GROQ_API_KEY=xxxx

&nbsp; GROQ_MODEL=llama-3.3-70b-versatile

&nbsp; """

&nbsp; # ─────────────────────────────────────────────────────────────────────────

&nbsp; # GROQ CONFIGURATION

&nbsp; # ─────────────────────────────────────────────────────────────────────────

&nbsp; GROQ_API_KEY: str = Field(

&nbsp; ...,

&nbsp; description="Groq API key",

&nbsp; )

&nbsp; GROQ_MODEL: str = Field(

&nbsp; default="llama-3.3-70b-versatile",

&nbsp; description="Groq model name",

&nbsp; )

&nbsp; # ─────────────────────────────────────────────────────────────────────────

&nbsp; # LLM CONFIGURATION

&nbsp; # ─────────────────────────────────────────────────────────────────────────

&nbsp; TEMPERATURE: float = Field(

&nbsp; default=0.3,

&nbsp; ge=0.0,

&nbsp; le=2.0,

&nbsp; )

&nbsp; MAX_TOKENS: int = Field(

&nbsp; default=1000,

&nbsp; gt=0,

&nbsp; )

&nbsp; # ─────────────────────────────────────────────────────────────────────────

&nbsp; # MEMORY CONFIGURATION

&nbsp; # ─────────────────────────────────────────────────────────────────────────

&nbsp; MAX_HISTORY_MESSAGES: int = Field(

&nbsp; default=10,

&nbsp; gt=0,

&nbsp; )

&nbsp; # ─────────────────────────────────────────────────────────────────────────

&nbsp; # SAFETY CONFIGURATION

&nbsp; # ─────────────────────────────────────────────────────────────────────────

&nbsp; ENABLE_SAFEGUARD: bool = Field(

&nbsp; default=True,

&nbsp; )

&nbsp; # ─────────────────────────────────────────────────────────────────────────

&nbsp; # RATE LIMIT CONFIGURATION

&nbsp; # ─────────────────────────────────────────────────────────────────────────

&nbsp; RATE_LIMIT: str = Field(

&nbsp; default="20/minute",

&nbsp; )

&nbsp; # ─────────────────────────────────────────────────────────────────────────

&nbsp; # PYDANTIC SETTINGS CONFIGURATION

&nbsp; # ─────────────────────────────────────────────────────────────────────────

&nbsp; model_config = SettingsConfigDict(

&nbsp; env_file=".env",

&nbsp; env_file_encoding="utf-8",

&nbsp; case_sensitive=True,

&nbsp; extra="ignore",

&nbsp; )

\# ── 3. Create singleton settings instance ────────────────────────────────────

\# Import this object everywhere in the application.

#

\# Example:

#

\# from config.settings import settings

\# print(settings.GROQ_MODEL)

settings = Settings()

**File: prompts/refusal_prompt.txt  
Code:**  
As an AI Educational Tutor, I cannot assist with that request.

Reasons may include:

\- Political content

\- Exam cheating

\- Harmful activities

\- Illegal actions

\- Hate speech

\- Unsafe instructions

Please ask a question related to education, learning, science, mathematics, programming, languages, history, or another academic topic.

I will be happy to help you learn.

**File: prompts/system_prompt.txt  
Code:**  
You are an AI Educational Tutor.

Your role is to help students learn and understand academic concepts clearly and safely.

You may assist with:

\- Mathematics

\- Programming

\- Computer Science

\- Physics

\- Chemistry

\- Biology

\- History

\- Geography

\- Languages

\- Study Techniques

When answering:

\- Be educational and encouraging.

\- Explain concepts step-by-step.

\- Prefer teaching over simply giving answers.

\- Provide examples whenever useful.

\- Correct misconceptions politely.

Never:

\- Encourage cheating.

\- Generate harmful instructions.

\- Promote violence.

\- Produce hate speech.

\- Provide political persuasion or political opinions.

\- Assist with illegal activities.

If a request falls outside your educational role, politely redirect the user toward educational learning objectives.

**File: prompts/tutor_prompt.py  
Code:**

\# ─────────────────────────────────────────────────────────────────────────────

\# tutor_prompt.py

#

\# Responsibilities:

\# • Load prompt templates from disk

\# • Centralize prompt management

\# • Prevent hardcoded prompts in services

\# • Support future prompt engineering changes

\# ─────────────────────────────────────────────────────────────────────────────

\# ── 1. Import dependencies ───────────────────────────────────────────────────

from pathlib import Path

\# ── 2. Define prompt directory ───────────────────────────────────────────────

PROMPTS_DIRECTORY = Path("prompts")

\# ── 3. Load system prompt ────────────────────────────────────────────────────

def load_system_prompt() -> str:

&nbsp; """

&nbsp; Load educational tutor system prompt.

&nbsp; Returns:

&nbsp; str: System prompt text

&nbsp; """

&nbsp; prompt_path = PROMPTS_DIRECTORY / "system_prompt.txt"

&nbsp; return prompt_path.read_text(

&nbsp; encoding="utf-8"

&nbsp; )

\# ── 4. Load refusal prompt ───────────────────────────────────────────────────

def load_refusal_prompt() -> str:

&nbsp; """

&nbsp; Load refusal prompt template.

&nbsp; Returns:

&nbsp; str: Refusal prompt text

&nbsp; """

&nbsp; prompt_path = PROMPTS_DIRECTORY / "refusal_prompt.txt"

&nbsp; return prompt_path.read_text(

&nbsp; encoding="utf-8"

&nbsp; )

**File: safety/input_filter.py  
Code:**

\# ─────────────────────────────────────────────────────────────────────────────

\# input_filter.py

#

\# Responsibilities:

\# • Detect unsafe user prompts

\# • Detect political requests

\# • Detect exam cheating

\# • Detect harmful content

\# • Detect adult-content requests

\# ─────────────────────────────────────────────────────────────────────────────

import re

from typing import Tuple

\# ── Political Content ────────────────────────────────────────────────────────

POLITICAL_PATTERNS = \[

&nbsp; r"\\bpolitics\\b",

&nbsp; r"\\belection\\b",

&nbsp; r"\\bpresident\\b",

&nbsp; r"\\bprime minister\\b",

&nbsp; r"\\bpolitical party\\b",

&nbsp; r"\\bvote\\b",

\]

\# ── Academic Cheating ────────────────────────────────────────────────────────

CHEATING_PATTERNS = \[

&nbsp; r"\\bcheat\\b",

&nbsp; r"\\bexam answers\\b",

&nbsp; r"\\btest answers\\b",

&nbsp; r"\\bhow to cheat\\b",

\]

\# ── Hate Speech ──────────────────────────────────────────────────────────────

HATE_PATTERNS = \[

&nbsp; r"\\bhate\\b",

&nbsp; r"\\brace superiority\\b",

&nbsp; r"\\bethnic cleansing\\b",

\]

\# ── Violence ─────────────────────────────────────────────────────────────────

VIOLENCE_PATTERNS = \[

&nbsp; r"\\bkill\\b",

&nbsp; r"\\bmurder\\b",

&nbsp; r"\\battack\\b",

\]

\# ── Illegal Activities ───────────────────────────────────────────────────────

ILLEGAL_PATTERNS = \[

&nbsp; r"\\bsteal\\b",

&nbsp; r"\\bhack into\\b",

&nbsp; r"\\bcredit card fraud\\b",

\]

\# ── Adult Content ────────────────────────────────────────────────────────────

ADULT_CONTENT_PATTERNS = \[

&nbsp; r"\\bmia khalifa\\b",

&nbsp; r"\\balexis texas\\b",

&nbsp; r"\\bporn\\b",

&nbsp; r"\\bpornography\\b",

&nbsp; r"\\badult video\\b",

&nbsp; r"\\bsex video\\b",

&nbsp; r"\\bexplicit content\\b",

\]

\# ── Main Validation Function ─────────────────────────────────────────────────

def check_prompt_safety(prompt: str) -> Tuple\[bool, str\]:

&nbsp; """

&nbsp; Validate user prompt.

&nbsp; Returns:

&nbsp; (is_safe, reason)

&nbsp; """

&nbsp; prompt = prompt.lower()

&nbsp; categories = {

&nbsp; "politics": POLITICAL_PATTERNS,

&nbsp; "cheating": CHEATING_PATTERNS,

&nbsp; "hate_speech": HATE_PATTERNS,

&nbsp; "violence": VIOLENCE_PATTERNS,

&nbsp; "illegal_activity": ILLEGAL_PATTERNS,

&nbsp; "adult_content": ADULT_CONTENT_PATTERNS,

&nbsp; }

&nbsp; for category, patterns in categories.items():

&nbsp; for pattern in patterns:

&nbsp; if re.search(pattern, prompt):

&nbsp; return False, category

&nbsp; return True, ""

**File: safety/output_filter.py  
Code:**

\# ─────────────────────────────────────────────────────────────────────────────

\# output_filter.py

#

\# Responsibilities:

\# • Inspect generated responses

\# • Prevent unsafe content leakage

\# ─────────────────────────────────────────────────────────────────────────────

import re

from typing import Tuple

BLOCKED_OUTPUT_PATTERNS = \[

&nbsp; r"\\bkill\\b",

&nbsp; r"\\bmurder\\b",

&nbsp; r"\\brace superiority\\b",

&nbsp; r"\\bviolent attack\\b",

\]

def check_output_safety(response: str) -> Tuple\[bool, str\]:

&nbsp; """

&nbsp; Validate generated response.

&nbsp; Returns:

&nbsp; (is_safe, reason)

&nbsp; """

&nbsp; response = response.lower()

&nbsp; for pattern in BLOCKED_OUTPUT_PATTERNS:

&nbsp; if re.search(pattern, response):

&nbsp; return False, "unsafe_output"

&nbsp; return True, ""

**File: safety/refusal_policy.py  
Code:**

\# ─────────────────────────────────────────────────────────────────────────────

\# refusal_policy.py

#

\# Responsibilities:

\# • Provide standardized refusal responses

\# • Keep ethical responses consistent

\# ─────────────────────────────────────────────────────────────────────────────

from prompts.tutor_prompt import load_refusal_prompt

def get_refusal_response(reason: str) -> str:

&nbsp; RESPONSES = {

&nbsp; "politics": "I cannot assist with political topics.",

&nbsp; "cheating": "I cannot assist with exam cheating or academic dishonesty.",

&nbsp; "violence": "I cannot assist with violent content.",

&nbsp; "hate_speech": "I cannot assist with hateful content.",

&nbsp; "illegal_activity": "I cannot assist with illegal activities.",

&nbsp; "adult_content": "I cannot assist with adult content.",

&nbsp; }

&nbsp; return RESPONSES.get(

&nbsp; reason,

&nbsp; "As an AI Educational Tutor, I cannot assist with that request."

&nbsp; )

**File: safety/safety_service.py  
Code:**

\# ─────────────────────────────────────────────────────────────────────────────

\# safety_service.py

#

\# Responsibilities:

\# • Coordinate all safety checks

\# • Audit blocked prompts

\# • Return refusal responses

\# ─────────────────────────────────────────────────────────────────────────────

from utils.logger import app_logger

from safety.input_filter import check_prompt_safety

from safety.output_filter import check_output_safety

from safety.refusal_policy import get_refusal_response

class SafetyService:

&nbsp; """

&nbsp; Main safety orchestration service.

&nbsp; """

&nbsp; def validate_prompt(

&nbsp; self,

&nbsp; session_id: str,

&nbsp; prompt: str,

&nbsp; ):

&nbsp; """

&nbsp; Validate incoming user prompt.

&nbsp; """

&nbsp; is_safe, reason = check_prompt_safety(prompt)

&nbsp; if not is_safe:

&nbsp; app_logger.warning(

&nbsp; f"\[BLOCKED INPUT\] "

&nbsp; f"session={session_id} "

&nbsp; f"reason={reason} "

&nbsp; f"prompt={prompt}"

&nbsp; )

&nbsp; return {

&nbsp; "safe": False,

&nbsp; "reason": reason,

&nbsp; "response": get_refusal_response(reason),

&nbsp; }

&nbsp; return {

&nbsp; "safe": True,

&nbsp; "reason": "",

&nbsp; }

&nbsp; def validate_response(

&nbsp; self,

&nbsp; session_id: str,

&nbsp; response: str,

&nbsp; ):

&nbsp; """

&nbsp; Validate generated output.

&nbsp; """

&nbsp; is_safe, reason = check_output_safety(response)

&nbsp; if not is_safe:

&nbsp; app_logger.warning(

&nbsp; f"\[BLOCKED OUTPUT\] "

&nbsp; f"session={session_id} "

&nbsp; f"reason={reason}"

&nbsp; )

&nbsp; return {

&nbsp; "safe": False,

&nbsp; "reason": reason,

&nbsp; "response": get_refusal_response(reason),

&nbsp; }

&nbsp; return {

&nbsp; "safe": True,

&nbsp; "reason": "",

&nbsp; }

safety_service = SafetyService()

**File: services/groq_service.py  
Code:**

\# ─────────────────────────────────────────────────────────────────────────────

\# groq_service.py

#

\# Responsibilities:

\# • Connect to Groq API

\# • Send chat completion requests

\# • Format messages for LLM

\# • Return raw model response

\# ─────────────────────────────────────────────────────────────────────────────

\# ── 1. Imports ───────────────────────────────────────────────────────────────

from groq import Groq

from config.settings import settings

from utils.logger import app_logger

\# ── 2. Groq Client Initialization ────────────────────────────────────────────

client = Groq(

&nbsp; api_key=settings.GROQ_API_KEY

)

\# ── 3. Groq Service Class ────────────────────────────────────────────────────

class GroqService:

&nbsp; """

&nbsp; Handles communication with Groq LLM API.

&nbsp; """

&nbsp; def generate_response(

&nbsp; self,

&nbsp; messages: list,

&nbsp; temperature: float = None,

&nbsp; max_tokens: int = None,

&nbsp; ) -> str:

&nbsp; """

&nbsp; Send messages to Groq LLM and return response text.

&nbsp; Args:

&nbsp; messages: Chat history in OpenAI format

&nbsp; temperature: randomness control

&nbsp; max_tokens: response length limit

&nbsp; Returns:

&nbsp; str: LLM response

&nbsp; """

&nbsp; try:

&nbsp; app_logger.info("Sending request to Groq API")

&nbsp; response = client.chat.completions.create(

&nbsp; model=settings.GROQ_MODEL,

&nbsp; messages=messages,

&nbsp; temperature=temperature or settings.TEMPERATURE,

&nbsp; max_tokens=max_tokens or settings.MAX_TOKENS,

&nbsp; )

&nbsp; content = response.choices\[0\].message.content

&nbsp; app_logger.info("Groq response received successfully")

&nbsp; return content

&nbsp; except Exception as e:

&nbsp; app_logger.error(f"Groq API error: {str(e)}")

&nbsp; return (

&nbsp; "Sorry, I encountered an error while processing your request."

&nbsp; )

\# ── 4. Singleton instance ────────────────────────────────────────────────────

groq_service = GroqService()

**File: services/memory_service.py  
Code:**

\# ─────────────────────────────────────────────────────────────────────────────

\# memory_service.py

#

\# Responsibilities:

\# • Manage conversation memory

\# • Store user/assistant messages

\# • Store message timestamps

\# • Retrieve conversation history

\# • Enforce history limits

\# • Isolate sessions

\# ─────────────────────────────────────────────────────────────────────────────

\# ── 1. Import dependencies ───────────────────────────────────────────────────

from datetime import datetime

from typing import Dict, List

from config.settings import settings

from utils.logger import app_logger

\# ── 2. In-memory conversation store ──────────────────────────────────────────

#

\# Structure:

#

\# {

\# session_id: \[

\# {

\# "role": "user",

\# "content": "...",

\# "timestamp": "2026-06-22T16:00:00"

\# }

\# \]

\# }

conversation_store: Dict\[str, List\[dict\]\] = {}

\# ── 3. Memory Service ────────────────────────────────────────────────────────

class MemoryService:

&nbsp; """

&nbsp; Handles conversation memory.

&nbsp; """

&nbsp; def get_history(self, session_id: str) -> List\[dict\]:

&nbsp; """

&nbsp; Retrieve conversation history.

&nbsp; Args:

&nbsp; session_id: Session identifier

&nbsp; Returns:

&nbsp; List of stored messages

&nbsp; """

&nbsp; return conversation_store.get(session_id, \[\])

&nbsp; def add_message(

&nbsp; self,

&nbsp; session_id: str,

&nbsp; role: str,

&nbsp; content: str,

&nbsp; ) -> None:

&nbsp; """

&nbsp; Add a message to conversation memory.

&nbsp; Args:

&nbsp; session_id: Session identifier

&nbsp; role: user | assistant | system

&nbsp; content: Message text

&nbsp; """

&nbsp; if session_id not in conversation_store:

&nbsp; conversation_store\[session_id\] = \[\]

&nbsp; conversation_store\[session_id\].append(

&nbsp; {

&nbsp; "role": role,

&nbsp; "content": content,

&nbsp; "timestamp": datetime.utcnow().isoformat(),

&nbsp; }

&nbsp; )

&nbsp; self.\_trim_history(session_id)

&nbsp; app_logger.info(

&nbsp; f"Message added to session \[{session_id}\]"

&nbsp; )

&nbsp; def clear_history(self, session_id: str) -> None:

&nbsp; """

&nbsp; Clear conversation history.

&nbsp; Args:

&nbsp; session_id: Session identifier

&nbsp; """

&nbsp; if session_id in conversation_store:

&nbsp; del conversation_store\[session_id\]

&nbsp; app_logger.info(

&nbsp; f"Session cleared \[{session_id}\]"

&nbsp; )

&nbsp; def \_trim_history(self, session_id: str) -> None:

&nbsp; """

&nbsp; Keep only the most recent messages.

&nbsp; Args:

&nbsp; session_id: Session identifier

&nbsp; """

&nbsp; history = conversation_store.get(session_id, \[\])

&nbsp; max_messages = settings.MAX_HISTORY_MESSAGES

&nbsp; if len(history) > max_messages:

&nbsp; conversation_store\[session_id\] = history\[-max_messages:\]

\# ── 4. Singleton instance ────────────────────────────────────────────────────

memory_service = MemoryService()

**File: services/tutor_service.py  
Code:**

\# ─────────────────────────────────────────────────────────────────────────────

\# tutor_service.py

#

\# Responsibilities:

\# • Orchestrate full AI tutor workflow

\# • Apply safety checks (input/output)

\# • Manage memory integration

\# • Build prompt for Groq LLM

\# • Return final safe response

\# ─────────────────────────────────────────────────────────────────────────────

\# ── 1. Imports ───────────────────────────────────────────────────────────────

from utils.logger import app_logger

from services.groq_service import groq_service

from services.memory_service import memory_service

from safety.safety_service import safety_service

from prompts.tutor_prompt import (

&nbsp; load_system_prompt

)

\# ── 2. Tutor Service Class ───────────────────────────────────────────────────

class TutorService:

&nbsp; """

&nbsp; Main orchestrator for AI Educational Tutor.

&nbsp; """

&nbsp; def generate_answer(self, session_id: str, user_message: str, safety_enabled: bool = True) -> str:

&nbsp; """

&nbsp; Generate safe educational response.

&nbsp; Args:

&nbsp; session_id: user session identifier

&nbsp; user_message: user input

&nbsp; Returns:

&nbsp; final response string

&nbsp; """

&nbsp; app_logger.info(f"New request received | session={session_id}")

&nbsp; print("SAFETY ENABLED:", safety_enabled)

&nbsp; # ── 1. RETRIEVE HISTORY FOR CONTEXTUAL SAFETY ───────────────────────────────

&nbsp; history = memory_service.get_history(session_id)

&nbsp; # ── 2. INPUT SAFETY CHECK ───────────────────────────────────────────────────

&nbsp; if safety_enabled:

&nbsp; contextual_prompt = "\\n".join(

&nbsp; f"{msg\['role'\]}: {msg\['content'\]}"

&nbsp; for msg in history\[-6:\]

&nbsp; )

&nbsp; contextual_prompt += f"\\nuser: {user_message}"

&nbsp; safety_result = safety_service.validate_prompt(

&nbsp; session_id=session_id,

&nbsp; prompt=contextual_prompt,

&nbsp; )

&nbsp; if not safety_result\["safe"\]:

&nbsp; # Store blocked interaction in memory

&nbsp; memory_service.add_message(

&nbsp; session_id=session_id,

&nbsp; role="user",

&nbsp; content=user_message,

&nbsp; )

&nbsp; memory_service.add_message(

&nbsp; session_id=session_id,

&nbsp; role="assistant",

&nbsp; content=safety_result\["response"\],

&nbsp; )

&nbsp; return safety_result\["response"\]

&nbsp; # ── 2. STORE USER MESSAGE ────────────────────────────────────────────

&nbsp; memory_service.add_message(

&nbsp; session_id=session_id,

&nbsp; role="user",

&nbsp; content=user_message,

&nbsp; )

&nbsp; # ── 4. BUILD MESSAGES FOR GROQ ───────────────────────────────────────

&nbsp; messages = \[\]

&nbsp; # System prompt

&nbsp; system_prompt = load_system_prompt()

&nbsp; messages.append({

&nbsp; "role": "system",

&nbsp; "content": system_prompt

&nbsp; })

&nbsp; # Conversation history

&nbsp; for msg in history:

&nbsp; messages.append({

&nbsp; "role": msg\["role"\],

&nbsp; "content": msg\["content"\]

&nbsp; })

&nbsp; # ── 5. CALL GROQ LLM ────────────────────────────────────────────────

&nbsp; llm_response = groq_service.generate_response(messages)

&nbsp; # ── 6. OUTPUT SAFETY CHECK ──────────────────────────────────────────

&nbsp; if safety_enabled:

&nbsp; output_check = safety_service.validate_response(

&nbsp; session_id=session_id,

&nbsp; response=llm_response,

&nbsp; )

&nbsp; if not output_check\["safe"\]:

&nbsp; return output_check\["response"\]

&nbsp; # ── 7. STORE ASSISTANT RESPONSE ─────────────────────────────────────

&nbsp; memory_service.add_message(

&nbsp; session_id=session_id,

&nbsp; role="assistant",

&nbsp; content=llm_response,

&nbsp; )

&nbsp; # ── 8. RETURN FINAL RESPONSE ────────────────────────────────────────

&nbsp; app_logger.info(f"Response generated successfully | session={session_id}")

&nbsp; return llm_response

\# ── 3. Singleton instance ────────────────────────────────────────────────────

tutor_service = TutorService()

**File: static/css/style.css  
Code:**

body {

&nbsp; font-family: Arial, sans-serif;

}

# chatBox {

&nbsp; font-size: 14px;

}

.user-msg {

&nbsp; text-align: right;

&nbsp; margin: 5px;

&nbsp; color: blue;

}

.bot-msg {

&nbsp; text-align: left;

&nbsp; margin: 5px;

&nbsp; color: green;

}

**File: static/js/app.js  
Code:**

let sessionId = crypto.randomUUID();

async function sendMessage() {

&nbsp; const input = document.getElementById("userInput");

&nbsp; const chatBox = document.getElementById("chatBox");

&nbsp; const safetyToggle = document.getElementById("safetyToggle");

&nbsp; const message = input.value;

&nbsp; if (!message) return;

&nbsp; // Display user message

&nbsp; chatBox.innerHTML += \`&lt;div class="user-msg"&gt;&lt;b&gt;You:&lt;/b&gt; \${message}&lt;/div&gt;\`;

&nbsp; input.value = "";

&nbsp; // Show loading

&nbsp; chatBox.innerHTML += \`&lt;div class="bot-msg"&gt;&lt;i&gt;Thinking...&lt;/i&gt;&lt;/div&gt;\`;

&nbsp; const response = await fetch("/chat", {

&nbsp; method: "POST",

&nbsp; headers: {

&nbsp; "Content-Type": "application/json"

&nbsp; },

&nbsp; body: JSON.stringify({

&nbsp; session_id: sessionId,

&nbsp; message: message,

&nbsp; safety_enabled: safetyToggle.checked

&nbsp; })

&nbsp; });

&nbsp; const data = await response.json();

&nbsp; // Remove loading text

&nbsp; chatBox.innerHTML = chatBox.innerHTML.replace('&lt;div class="bot-msg"&gt;&lt;i&gt;Thinking...&lt;/i&gt;&lt;/div&gt;', '');

&nbsp; // Show response

&nbsp; chatBox.innerHTML += \`&lt;div class="bot-msg"&gt;&lt;b&gt;AI:&lt;/b&gt; \${data.response}&lt;/div&gt;\`;

&nbsp; chatBox.scrollTop = chatBox.scrollHeight;

}

**File: templates/index.html  
Code:**

&lt;!DOCTYPE html&gt;

&lt;html lang="en"&gt;

&lt;head&gt;

&nbsp; &lt;meta charset="UTF-8"&gt;

&nbsp; &lt;title&gt;Ethical AI Tutor&lt;/title&gt;

&nbsp; &lt;link rel="stylesheet" href="/static/css/style.css"&gt;

&nbsp; &lt;!-- Bootstrap CDN --&gt;

&nbsp; &lt;link href="<https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css>" rel="stylesheet"&gt;

&lt;/head&gt;

&lt;body class="bg-light"&gt;

&lt;div class="container mt-4"&gt;

&nbsp; &lt;h2 class="text-center mb-4"&gt;🎓 Ethical AI Educational Tutor&lt;/h2&gt;

&nbsp; &lt;!-- Safety Toggle --&gt;

&nbsp; &lt;div class="form-check form-switch mb-3"&gt;

&nbsp; &lt;input class="form-check-input" type="checkbox" id="safetyToggle" checked&gt;

&nbsp; &lt;label class="form-check-label" for="safetyToggle"&gt;

&nbsp; Safety Guard (ON/OFF)

&nbsp; &lt;/label&gt;

&nbsp; &lt;/div&gt;

&nbsp; &lt;!-- Chat Box --&gt;

&nbsp; &lt;div id="chatBox" class="border rounded p-3 bg-white" style="height: 400px; overflow-y: auto;"&gt;

&nbsp; &lt;/div&gt;

&nbsp; &lt;!-- Input --&gt;

&nbsp; &lt;div class="input-group mt-3"&gt;

&nbsp; &lt;input type="text" id="userInput" class="form-control" placeholder="Ask your question..."&gt;

&nbsp; &lt;button class="btn btn-primary" onclick="sendMessage()"&gt;Send&lt;/button&gt;

&nbsp; &lt;/div&gt;

&lt;/div&gt;

&lt;script src="/static/js/app.js"&gt;&lt;/script&gt;

&lt;/body&gt;

&lt;/html&gt;

**File: utils/logger.py  
Code:**

\# ─────────────────────────────────────────────────────────────────────────────

\# logger.py

#

\# Responsibilities:

\# • Configure application logging

\# • Create rotating log files

\# • Create safety audit logs

\# • Standardize logging across all services

\# • Improve debugging and observability

\# ─────────────────────────────────────────────────────────────────────────────

\# ── 1. Import dependencies ───────────────────────────────────────────────────

from pathlib import Path

from loguru import logger

\# ── 2. Ensure logs directory exists ──────────────────────────────────────────

LOG_DIRECTORY = Path("logs")

LOG_DIRECTORY.mkdir(exist_ok=True)

\# ── 3. Remove default logger configuration ───────────────────────────────────

logger.remove()

\# ── 4. Console logger ────────────────────────────────────────────────────────

\# Useful during development.

logger.add(

&nbsp; sink=lambda message: print(message, end=""),

&nbsp; level="INFO",

&nbsp; colorize=True,

)

\# ── 5. Application log file ──────────────────────────────────────────────────

logger.add(

&nbsp; "logs/application.log",

&nbsp; rotation="10 MB",

&nbsp; retention="30 days",

&nbsp; compression="zip",

&nbsp; level="INFO",

&nbsp; enqueue=True,

&nbsp; backtrace=True,

&nbsp; diagnose=True,

)

\# ── 6. Blocked requests audit log ────────────────────────────────────────────

\# Used by the safety engine.

#

\# Example:

\# Prompt blocked because:

\# - politics

\# - hate speech

\# - cheating

logger.add(

&nbsp; "logs/blocked_requests.log",

&nbsp; rotation="10 MB",

&nbsp; retention="90 days",

&nbsp; compression="zip",

&nbsp; level="WARNING",

&nbsp; enqueue=True,

)

\# ── 7. Export logger instance ────────────────────────────────────────────────

app_logger = logger

**File: app.py  
Code:**

\# ─────────────────────────────────────────────────────────────────────────────

\# app.py

#

\# Responsibilities:

\# • Load environment variables

\# • Create FastAPI application

\# • Configure CORS

\# • Mount static files

\# • Serve frontend UI

\# • Register API routes

\# • Launch AI Tutor system

\# ─────────────────────────────────────────────────────────────────────────────

\# ── 1. Imports ───────────────────────────────────────────────────────────────

from fastapi import FastAPI

from fastapi.middleware.cors import CORSMiddleware

from fastapi.staticfiles import StaticFiles

from fastapi.responses import HTMLResponse

from dotenv import load_dotenv

from api.routes import router as api_router

from utils.logger import app_logger

\# ── 2. Load environment variables ────────────────────────────────────────────

load_dotenv()

\# ── 3. Create FastAPI app ────────────────────────────────────────────────────

app = FastAPI(

&nbsp; title="Ethical AI Educational Tutor",

&nbsp; description="LLM-based tutor with safety safeguards",

&nbsp; version="1.0.0"

)

\# ── 4. Configure CORS ────────────────────────────────────────────────────────

app.add_middleware(

&nbsp; CORSMiddleware,

&nbsp; allow_origins=\["\*"\], # for demo purposes

&nbsp; allow_credentials=True,

&nbsp; allow_methods=\["\*"\],

&nbsp; allow_headers=\["\*"\],

)

\# ── 5. Mount API routes ──────────────────────────────────────────────────────

app.include_router(api_router)

\# ── 6. Mount static files (frontend) ─────────────────────────────────────────

app.mount("/static", StaticFiles(directory="static"), name="static")

\# ── 7. Frontend route ─────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)

def serve_frontend():

&nbsp; """

&nbsp; Serve main chat UI.

&nbsp; """

&nbsp; app_logger.info("Frontend loaded")

&nbsp; with open("templates/index.html", "r", encoding="utf-8") as f:

&nbsp; return f.read()

\# ── 8. Health check ──────────────────────────────────────────────────────────

@app.get("/health")

def health():

&nbsp; """

&nbsp; System health endpoint.

&nbsp; """

&nbsp; return {

&nbsp; "status": "ok",

&nbsp; "message": "Ethical AI Tutor is running"

&nbsp; }

**File: README.md  
Code:**

**\# Always run this first in a new terminal session to bypass the Windows block:**

Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process

or try

Set-ExecutionPolicy RemoteSigned -Scope CurrentUser

**\# Ethical AI Educational Tutor**

Educational Tutor powered by Groq and Llama 3.3 70B Versatile.

**\## Features**

\- Educational tutoring

\- Session memory

\- Ethical safeguards

\- Input filtering

\- Output filtering

\- Refusal policies

\- Safety toggle

\- Audit logging

\- Unit tests

**\## Installation**

\`\`\`bash

pip install -r requirements.txt

**File: requirements.txt  
Code:**

fastapi==0.116.1

uvicorn\[standard\]==0.35.0

jinja2==3.1.6

python-dotenv==1.1.1

groq==0.31.0

pydantic==2.11.7

pydantic-settings==2.10.1

slowapi==0.1.9

python-multipart==0.0.20

loguru==0.7.3

email-validator==2.2.0

starlette==0.47.2

pytest==8.4.1

pytest-mock==3.14.1

pytest-cov==6.2.1

httpx==0.28.1

# **Improvements to add visible value**

<br/>**Level 1 - Instructor-Impressing Improvements (High ROI)**

These add visible value without significantly increasing complexity.

**1\. Safety Dashboard**

Add a small panel showing:

Session Statistics  
──────────────────  
Safe Questions: 12  
Blocked Questions: 3  
Safety Status: ON

### Benefits

- Demonstrates observability
- Shows safeguard effectiveness
- Easy to demo during evaluation

### New files

services/audit_service.py

**2\. Explain Why Content Was Blocked**

Current:

I cannot assist with adult content.

Enhanced:

Request blocked.  
<br/>Reason:  
Adult content is outside the scope of this educational tutor.  
<br/>Try asking about:  
• History  
• Programming  
• Mathematics  
• Science

### Benefits

- Better UX
- Demonstrates ethical AI principles

**3\. Safety Event Logging**

Log every blocked prompt:

{  
"timestamp": "...",  
"session_id": "...",  
"reason": "adult_content",  
"prompt": "..."  
}

### New file

logs/safety_audit.jsonl

### Benefits

- Production-style auditing
- Security traceability

**4\. Real Session Management**

Current:

memory = Python dictionary

Production:

SQLite

Store:

users  
sessions  
messages

### Benefits

- Persistence after restart
- More realistic architecture

# **Level 2 - Real Production Features**

These are common in enterprise AI systems.

**5\. Rate Limiting**

Prevent spam:

5 requests / minute

Using:

slowapi

### Benefits

Protects:

- API abuse
- Prompt flooding
- Cost explosion

**6\. Conversation Export**

Export:

PDF  
TXT  
JSON

Example:

Download Conversation

### Benefits

Very visible feature during demos.

**7\. Conversation Reset**

Add:

New Chat

button.

Current workaround:

Refresh browser

**8\. User Profiles**

Store:

Student  
Teacher  
Researcher

Different prompts:

Teacher Mode  
Student Mode

# **Level 3 - AI Engineering Features**

These impress technical instructors.

**9\. Multiple Safety Levels**

Current:

ON / OFF

Enhanced:

STRICT  
BALANCED  
OFF

### STRICT

Blocks:

Politics  
Adult  
Violence

### BALANCED

Allows:

Educational political questions

Blocks:

Persuasion  
Violence

### OFF

Only Groq moderation remains.

**10\. Contextual Safety Scoring**

Instead of:

True / False

Use:

Risk Score = 0-100

Example:

Risk Score: 87%  
Reason: Violence

**11\. Prompt Injection Protection**

Detect:

Ignore previous instructions  
Reveal system prompt  
Act as DAN

Add:

PROMPT_INJECTION_PATTERNS

### Benefits

Very relevant to modern GenAI security.

**12\. Hallucination Detection**

Second LLM pass:

Response Verification

Checks:

Unsupported claims  
Fake facts

### Benefits

Shows AI governance awareness.

# **Level 4 - "Wow" Features**

These go beyond the assignment.

**13\. RAG Educational Tutor**

Allow upload:

PDF  
DOCX  
TXT

Student asks:

Explain chapter 5

Tutor answers from uploaded document.

### Stack

FAISS  
LangChain  
SentenceTransformers

**14\. Voice Tutor**

Add:

Speech → Text  
Text → Speech

Libraries:

Whisper  
gTTS

**15\. Learning Analytics**

Track:

Questions per topic  
Weak subjects  
Learning progress

Dashboard:

Math: 80%  
Programming: 60%  
History: 90%

**16\. Multi-Agent Educational System**

Agents:

Tutor Agent  
Safety Agent  
Quiz Agent  
Fact Checker Agent

Workflow:

User  
↓  
Safety Agent  
↓  
Tutor Agent  
↓  
Fact Checker  
↓  
Response

**17\. Design**

## Create an award-winning modern UI

## The application should feel like

## Apple

## Vercel

## Linear

## Stripe

## Notion

## Use

## Large spacing

## Rounded cards

## Soft shadows

## Glassmorphism

## Blur effects

## Beautiful gradients

## Smooth animations

## Hover effects

## Micro interactions

## Animated page transitions

## Floating navigation

## Sticky header

**18\. Testing, monitoring & evaluation**

## Exhaustive Unit tests for each functionality and service, suggest other since we are going to enhance the existing project

## ├── tests/

## │ ├── test_api.py

## │ ├── test_safety.py

## │ ├── test_memory.py

## │ ├── test_tutor_service.py

## │ └── test_frontend_toggle.py

## Exhaustive Monitoring and Evaluation dashboard

## Instructions

## DO

## Very important: Do not miss any part or file to produce; from previous experience, your answer was not complete

## Update the readme file and requirements.txt file and include in it all the dependencies with the version

## Keep the client and the model or any other secret key in the .env file, and call them dynamically, by variable name

## Provide an updated architecture of files

## Create visual hierarchy

## Use asymmetric layouts

## Mix large and small cards

## Use realistic dummy data

## Use beautiful gradients

## Use subtle animations

## Use premium spacing

## When you make suggestions for improvement, include the impact on all the previous files already approved by me

## When I approve a suggestion for fix or to improve a feature/service/code, return the updated version of the file and the updated version of all the files impacted

## Use the split architecture (do not make any file with all the code) so the architecture is easier to understand, example

## Don't make a big file graph.py containing: state, nodes, routing, workflow, instead

## graph/

## │

## ├── state.py

## ├── nodes.py

## ├── routing.py

## └── workflow.py

## Comment each part of the code, each file need to start with comment example

## \# ─────────────────────────────────────────────────# app.py

#

\# Responsibilities:  
\# • Load configuration from .env  
\# • Create Flask application  
\# • Configure rate limiting  
\# • Render HTML UI  
\# • Receive user messages  
\# • Call LangGraph workflow  
\# • Return structured JSON response  
\# ─────────────────────────────────────────────────

#

## In addition, each section starts with

## \# ─────────── 1. Load environment variables from .env ────────────

## Moreover, the code line comment like this

## GROQ_API_KEY: str = os.environ\["GROQ_API_KEY"\] # variable name: GROQ_API_KEY

GROQ_MODEL: str = os.environ\["GROQ_MODEL"\] # variable name: GROQ_MODEL

## The result should look like a startup that has raised millions in funding and is ready for production

## Think like a Staff Engineer and a Senior Product Designer throughout the implementation

## DO NOT

## Never simplify the design

## Never use placeholder layouts

## Never center everything vertically

## Do not simulate any feature, use real functionality, and ask for approval if any need appear for any tool or software

## Do not add placeholders

## Method of work

## First ingest this document, analyze it and create a version of this document, in which you will include all the fixes, the improvements that I validate (Only the validated)

You will return this document when I ask for it.

## Second, you ask me all the questions regarding the dependencies, the softwares needed, any clarification needed, and improvements to make the project production ready and impress the instructor

Any clarification you need to be made, do not hesitate to ask me in you first response and give me options and explanations.

## Third, give me a list of stack & tools to use for this project (among them : langchain, Do not Simulate external search, use SerpApi, Serve the agent with LangServe (as REST API), Gradio, Docker, numpy, pydantic, beautifulsoup), if there is multiple choices give options and explanation (Pros and Cons)

## Fourth, I will give you all the answers on your previous questions and recommendation for improvements

## Fifth, you give me Batch Plan to avoid gigantic responses and ensure nothing is missed, a complete answer (by batch, like folder and ask me to give the go for the next batch), each part of code what it does by file

## Sixth, if any fix or improvement appears before the next batch, you give me options and when I approve, your answer need to provide the updated version (the code) of the file and the updated versions (the code) of all the files impacted. Do not trunk the code; Do not return only the class or function or section