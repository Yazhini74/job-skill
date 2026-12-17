# Prompt Engineering

## Prompt 1 - Skill Extraction

**Sample input:** "Candidates must know Python, SQL and teamwork."

### Original Prompt
Extract skills from this job description.

### Sample Output
The required skills are Python, SQL and teamwork.

### Improved Prompt
Extract only explicitly mentioned technical and soft skills.
Return the results as a valid JSON array without explanations.

### Sample Output
```json
["Python", "SQL", "Teamwork"]
```

### Measured Result
- Original: 3 skills identified, invalid JSON.
- Improved: 3 skills identified, valid JSON.

---

## Prompt 2 - Skill Normalization

**Sample input:** JS, ML, JavaScript

### Original Prompt
List these skills.

### Sample Output
JS, ML, JavaScript

### Improved Prompt
Convert abbreviations to their standard skill names and
remove duplicate skills.

### Sample Output
JavaScript, Machine Learning

### Measured Result
- Original: 3 entries, including one duplicate skill.
- Improved: 2 unique standardized skills.

---

## Prompt 3 - Text Summarization

**Sample input:** Python is used for programming, data analysis,
automation and artificial intelligence.

### Original Prompt
Summarize the paragraph.

### Sample Output
Python is used for many different purposes.

### Improved Prompt
Summarize the paragraph in one sentence while preserving
all four mentioned applications.

### Sample Output
Python supports programming, data analysis, automation
and artificial intelligence.

### Measured Result
- Original: 0 of 4 specific applications preserved.
- Improved: 4 of 4 applications preserved.

---

## Prompt 4 - Professional Email

### Original Prompt
Write an email for an internship.

### Sample Output
Dear Sir/Madam,
I am interested in an internship. Please consider my request.

### Improved Prompt
Write a concise professional internship enquiry email
for a third-year CSE student. Include a subject, introduction,
technical interests and a polite request.

### Sample Output
Subject: Internship Enquiry - Computer Science Student

Dear Hiring Manager,

I am a third-year Computer Science and Engineering student
interested in software development and artificial intelligence.
I would appreciate the opportunity to apply for an internship
at your organization.

Thank you for your consideration.

Regards,
Yazhini

### Measured Result
The improved output includes all four requested email elements.

---

## Prompt 5 - Presentation Outline

### Original Prompt
Make a presentation about my AI project.

### Sample Output
- Introduction
- Project details
- Conclusion

### Improved Prompt
Create a six-slide presentation outline for the Job Posting
Skill Extractor covering the problem, objectives, workflow,
implementation, testing and conclusion.

### Sample Output
1. Problem Statement
2. Project Objectives
3. AI Workflow
4. Implementation
5. Testing and Validation
6. Conclusion

### Measured Result
- Original: 3 general sections.
- Improved: 6 requested project-specific sections.
