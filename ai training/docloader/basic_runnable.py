from langchain_core.runnables import Runnable
class MyRunnable(Runnable):
    def invoke(self,input):
        return input.upper()
runnable=MyRunnable()
result=runnable.invoke("hello world")
print(result)
result=runnable.invoke("LangChain is awesome")
print(result)

from langchain_core.runnables import RunnableLambda
uppercase_runnable = RunnableLambda(lambda x: x.upper())
res = uppercase_runnable.invoke("langchain")

print(res)