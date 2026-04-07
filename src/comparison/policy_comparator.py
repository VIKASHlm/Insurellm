def compare_policies(llm, old_summary, new_summary):
    prompt = f"""
You are a loan underwriting analyst.

Compare OLD vs NEW policy.

Return output in EXACT format:

### COMPARISON TABLE
| Attribute | OLD | NEW | CHANGE |
|-----------|-----|-----|--------|
| Coverage | ... | ... | Improved/Reduced/Same |
| Sum Insured | ... | ... | Increased/Decreased/Same |
| Waiting Period | ... | ... | Increased/Reduced/Same |
| Exclusions | ... | ... | More/Less/Same |

### RISK SCORES
Coverage: (-2 to +2)
Sum Insured: (-3 to +3)
Waiting Period: (-2 to +2)
Exclusions: (-3 to +3)

### FINAL REPORT
- Risk Impact: Low/Medium/High
- Borrower Protection: Improved/Reduced
- Recommendation: Approve / Conditional / Reject

OLD POLICY:
{old_summary}

NEW POLICY:
{new_summary}
"""

    return llm.invoke(prompt)