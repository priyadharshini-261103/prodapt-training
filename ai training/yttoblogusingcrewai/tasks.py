from crewai import Task
from tools import youtube_channel_tool

from agents import researcher,writer

##Research Task
#def research_task(agent, topic):
research_task=Task(
    description=("Identify the video {topic} "
                "Get detailed information about the video from the channel."
    ),
    expected_output="A comprehensive 3 paragraphs long report based on the {topic} of video content",
    agent=researcher,
    tools=[youtube_channel_tool],
)
##Write Task
#def write_task(agent, topic):
write_task=Task(
    description=("Get the information from the youtube channel on the topic {topic}."),
    expected_output="Summarize the info from the youtube channel on the topic {topic} and create the content for the blog",
    agent=writer,
    tools=[youtube_channel_tool],
    async_execution=False,
    output_file="blog-post.md" #Example of output customization
)
