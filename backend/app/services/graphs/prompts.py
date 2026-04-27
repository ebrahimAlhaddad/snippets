from langchain_core.prompts import PromptTemplate

# =========================
# prompts
# =========================

REGENERATE_PROMPT = PromptTemplate(
       ### implementation sanitized for privacy ###

    template=("""
You are a workflow controller. Decide whether another generation pass is required.
Regenerate only when logs indicate meaningful failure conditions.

Please respond with only true/false with the following format:
{{
    "regenerate": true/false
}}

---
REDACTED:  
{REDACTED}

REDACTED:  
{REDACTED}

REDACTED:  
{REDACTED}

REDACTED:  
{REDACTED}
""")
)


CONDENSED_PROMPT = PromptTemplate(
       ### implementation sanitized for privacy ###

    template=("""
REDACTED
If *redacted*
 

%% REDACTED %%  
{REDACTED}

%% REDACTED %%  
{REDACTED}

%% REDACTED %%  
{REDACTED}
              
%% REDACTED %%  
{REDACTED}
              
%% REDACTED %%  
{REDACTED}

%% INSTRUCTIONS %%
*redacted*
"""))

