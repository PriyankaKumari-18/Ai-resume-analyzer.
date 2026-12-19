"""Export plain-text feedback without personal contact information."""
def generate_report(result):
    coverage = result['skill_coverage']
    coverage_text = 'Not available' if coverage is None else f'{coverage}%'
    lines = [
        'AI RESUME ANALYZER — ANALYSIS REPORT',
        'This is a heuristic keyword/text match, not an official ATS score.', '',
        f"Estimated match score: {result['score']}%",
        f'Skill coverage: {coverage_text}',
        f"TF-IDF text similarity: {result['text_similarity']}%", '',
        'MATCHED SKILLS', ', '.join(result['matched_skills']) or 'None detected', '',
        'MISSING JOB SKILLS', ', '.join(result['missing_skills']) or 'None detected', '',
        'RESUME SECTIONS',
    ]
    lines += [f"{k}: {'Detected' if v else 'Not detected'}" for k, v in result['sections'].items()]
    lines += ['', 'RECOMMENDATIONS'] + [f'- {item}' for item in result['suggestions']]
    return '\n'.join(lines)
