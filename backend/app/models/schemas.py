from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class AudienceLevel(str, Enum):
    beginner = "beginner"
    advanced = "advanced"


class AnalyzeRequest(BaseModel):
    repo_url: str = Field(..., description="Public GitHub repository URL")
    branch: Optional[str] = Field(None, description="Branch to analyze, defaults to repo's default branch")
    audience: AudienceLevel = AudienceLevel.beginner


class FileNode(BaseModel):
    name: str
    path: str
    type: str  # "dir" | "file"
    language: Optional[str] = None
    size: Optional[int] = None
    children: Optional[List["FileNode"]] = None


FileNode.model_rebuild()


class RepoMeta(BaseModel):
    owner: str
    name: str
    full_name: str
    url: str
    default_branch: str
    description: Optional[str] = None
    stars: Optional[int] = None
    forks: Optional[int] = None
    primary_language: Optional[str] = None
    languages: Dict[str, int] = {}
    topics: List[str] = []


class KeyComponent(BaseModel):
    path: str
    kind: str  # "entrypoint" | "config" | "core-module" | "test" | "docs"
    reason: str


class ArchitectureReport(BaseModel):
    tree: FileNode
    key_components: List[KeyComponent]
    module_map: List[Dict[str, Any]] = []
    diagram_mermaid: str


class RuntimeFlow(BaseModel):
    steps: List[str]
    entrypoints: List[str]
    diagram_mermaid: str


class SummaryReport(BaseModel):
    tldr: str
    purpose: str
    technologies: List[str]
    functionality: List[str]
    audience: AudienceLevel


class CodeWalkthroughItem(BaseModel):
    path: str
    symbol: str
    kind: str  # function/class/module
    explanation: str
    beginner_notes: Optional[str] = None


class AnalyzeResponse(BaseModel):
    session_id: str
    meta: RepoMeta
    summary: SummaryReport
    runtime: RuntimeFlow
    architecture: ArchitectureReport
    walkthrough: List[CodeWalkthroughItem]
    indexed_files: int
    warnings: List[str] = []


class QARequest(BaseModel):
    session_id: str
    question: str
    audience: AudienceLevel = AudienceLevel.beginner


class QAResponse(BaseModel):
    answer: str
    sources: List[str]


class DocEnhanceRequest(BaseModel):
    session_id: str


class DocEnhanceResponse(BaseModel):
    original_readme_found: bool
    improved_readme_markdown: str
    suggestions: List[str]


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    email: str
    password: str = Field(..., min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: str
    password: str


class VerifyEmailRequest(BaseModel):
    email: str
    otp: str


class ResendOtpRequest(BaseModel):
    email: str
    purpose: str = "verify"  # "verify" | "reset"


class ForgotPasswordRequest(BaseModel):
    email: str


class ResetPasswordRequest(BaseModel):
    email: str
    otp: str
    new_password: str = Field(..., min_length=8, max_length=128)


class AuthUserOut(BaseModel):
    id: int
    name: Optional[str] = None
    email: str
    avatar_url: Optional[str] = None
    is_verified: bool


class MeResponse(BaseModel):
    authenticated: bool
    user: Optional[AuthUserOut] = None


class MessageResponse(BaseModel):
    message: str


class HistoryItem(BaseModel):
    id: int
    session_id: str
    repo_url: str
    full_name: str
    kind: str
    audience: AudienceLevel
    tldr: Optional[str] = None
    created_at: str


class CompareRequest(BaseModel):
    repo_url_a: str
    repo_url_b: str
    audience: AudienceLevel = AudienceLevel.beginner


class CompareResponse(BaseModel):
    session_id_a: str
    session_id_b: str
    summary_a: SummaryReport
    summary_b: SummaryReport
    comparison_markdown: str
    verdict_table: List[Dict[str, str]]
