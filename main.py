import os
from dotenv import load_dotenv
from jira import JIRA

# Load credentials
load_dotenv()

jira_options = {'server': os.getenv('JIRA_SERVER')}
jira = JIRA(options=jira_options, basic_auth=(os.getenv('JIRA_EMAIL'), os.getenv('JIRA_API_TOKEN')))

# Test connection by printing the current user
myself = jira.myself()
print(f"Connected to Jira as: {myself['displayName']}")

# List first 5 projects
print("\nVisible Projects:")
for project in jira.projects()[:5]:
    print(f"- {project.key}: {project.name}")
