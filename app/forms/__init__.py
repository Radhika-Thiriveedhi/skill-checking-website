"""Form package exports."""

from app.forms.assessment_forms import AssessmentForm, PracticalTaskForm
from app.forms.assignment_forms import AssignmentForm
from app.forms.attempt_forms import AttemptAnswerForm
from app.forms.auth_forms import (
    CandidateRegisterForm,
    EvaluatorRegisterForm,
    ForgotPasswordForm,
    LoginForm,
    RegisterForm,
    ResetPasswordForm,
)
from app.forms.evaluation_forms import EvaluationForm
from app.forms.feedback_forms import FeedbackForm
from app.forms.organization_forms import OrganizationForm, OrganizationMemberForm
from app.forms.profile_forms import CandidateProfileForm, EvaluatorProfileForm
from app.forms.question_forms import QuestionForm
from app.forms.skill_forms import CandidateSkillForm, SkillForm
from app.forms.submission_forms import ProjectSubmissionForm

__all__ = [
    "LoginForm",
    "RegisterForm",
    "CandidateRegisterForm",
    "EvaluatorRegisterForm",
    "ForgotPasswordForm",
    "ResetPasswordForm",
    "CandidateProfileForm",
    "EvaluatorProfileForm",
    "OrganizationForm",
    "OrganizationMemberForm",
    "SkillForm",
    "CandidateSkillForm",
    "AssessmentForm",
    "PracticalTaskForm",
    "QuestionForm",
    "AssignmentForm",
    "AttemptAnswerForm",
    "ProjectSubmissionForm",
    "EvaluationForm",
    "FeedbackForm",
]
