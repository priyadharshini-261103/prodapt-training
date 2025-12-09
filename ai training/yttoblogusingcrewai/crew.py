
from crewai import Crew,Process
from agents import researcher,writer
from tasks import research_task,write_task
# from tools import youtube_channel_tool
# from multiprocessing import Process

## Forming the tech-focused crew with some enhanced configuration
crew = Crew(
    agents=[researcher,writer],
    tasks=[research_task,write_task],
    verbose=True,
    process=Process.sequential, #Optional : Sequential task execution is default
    memory=True,
    cache=True,
    max_rpm=100,
    share_crew=True
)

## Start the task execution process with enhanced feedback
result = crew.kickoff(inputs={'topic': 'Best Agentic AI Framework','content': 'YouTube video content about agentic AI frameworks'})
print(result)



