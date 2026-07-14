import os
from dotenv import load_dotenv
from groq import Groq
from github import Github

load_dotenv()  # reads the .env file

# Test 1: Groq API
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
response = groq_client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[{"role": "user", "content": "Say hello in 5 words."}]
)
print("Groq says:", response.choices[0].message.content)

# Test 2: GitHub API
gh = Github(os.getenv("GITHUB_TOKEN"))
repo = gh.get_repo("octocat/Hello-World")  # a public test repo GitHub provides
print("GitHub repo fetched:", repo.full_name, "| stars:", repo.stargazers_count)