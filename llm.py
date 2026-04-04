"""
Unified LLM client.

Both OpenRouter and Ollama expose OpenAI-compatible chat/completions endpoints,
so we use the openai SDK as a single client for everything.
"""

from openai import OpenAI
from config import LLM_PROFILES, STEP_PROFILES, PROMPTS_DIR, SKILLS_DIR


def get_client(profile_name: str) -> tuple[OpenAI, dict]:
  """Return an OpenAI client and profile config for the given profile name."""
  profile = LLM_PROFILES[profile_name]
  client = OpenAI(
    base_url=profile["base_url"],
    api_key=profile["api_key"],
  )
  return client, profile


def call_llm(
  step: str,
  system_prompt: str,
  user_prompt: str,
  temperature: float | None = None,
  max_tokens: int | None = None,
) -> str:
  """
  Call the LLM assigned to a pipeline step.

  Args:
    step: Pipeline step name (key in STEP_PROFILES).
    system_prompt: System message content.
    user_prompt: User message content.
    temperature: Override profile temperature if set.
    max_tokens: Override profile max_tokens if set.

  Returns:
    The assistant's response text.
  """
  profile_name = STEP_PROFILES[step]
  client, profile = get_client(profile_name)

  response = client.chat.completions.create(
    model=profile["model"],
    messages=[
      {"role": "system", "content": system_prompt},
      {"role": "user", "content": user_prompt},
    ],
    temperature=temperature if temperature is not None else profile["temperature"],
    max_tokens=max_tokens if max_tokens is not None else profile["max_tokens"],
  )

  if response.choices[0].message.content is None:
    return ""

  return response.choices[0].message.content.strip()


def load_prompt(name: str) -> str:
  """Load a prompt template from the prompts/ directory."""
  path = PROMPTS_DIR / f"{name}.txt"
  return path.read_text(encoding="utf-8")

def load_skill(name: str) -> str:
  path = SKILLS_DIR / f"{name}/SKILL.md"
  return path.read_text(encoding="utf-8")
