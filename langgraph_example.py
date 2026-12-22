from typing import Annotated, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

load_dotenv()

llm = ChatGroq(model="openai/gpt-oss-120b")


class ChatState(TypedDict):
    messages: Annotated[list, add_messages]


def llm_node(state: ChatState):
    response = llm.invoke(state["messages"])
    return {"messages": [response]}


def action_node(state: ChatState):
    print("AI:", state["messages"][-1].content)
    return {}


graph_builder = StateGraph(ChatState)
graph_builder.add_node("llm", llm_node)
graph_builder.add_node("action", action_node)

graph_builder.add_edge(START, "llm")
graph_builder.add_edge("llm", "action")
graph_builder.add_edge("action", END)

graph = graph_builder.compile()

prompt = input("You: ")
graph.invoke(
    {
        "messages": [
            SystemMessage(content="You are a helpful assistant."),
            HumanMessage(content=prompt),
        ]
    }
)
