	
from crewai import Agent
from tools import youtube_channel_tool
#### Create a senior blog content researcher
researcher = Agent(
    role="Senior Blog Content Researcher",
    goal="get the relevant video content for the topic {topic} from YT channel",
        verbose=True,
        memory=True,
        backstory=("Expert in understanding videos in AI Data Science , Machine Learning And Gen AI and providing suggestion"),
        tools=[youtube_channel_tool],
        allow_delegation=True,
)

##### Create a blog content writer
writer = Agent(
        role="Blog Content Writer",
        goal="write a blog post based on the topic {topic} and the content {content}",
        verbose=True,
        memory=True,
        backstory=("Expert in writing blog posts for AI Data Science, Machine Learning And Gen AI"),
        tools=[youtube_channel_tool],
        allow_delegation=False,
        )