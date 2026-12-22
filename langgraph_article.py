from typing import TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import END, START, StateGraph

load_dotenv()

llm = ChatGroq(model="openai/gpt-oss-120b")


class ArticleState(TypedDict):
    prompt: str
    context: str
    outline: str
    article: str
    has_copyright: bool


def research(state: ArticleState):
    response = llm.invoke(
        [
            SystemMessage(content="Give short research notes on this topic."),
            HumanMessage(content=state["prompt"]),
        ]
    )
    return {"context": response.content}


def outline(state: ArticleState):
    response = llm.invoke(
        [
            SystemMessage(content="Create a short article outline using this context."),
            HumanMessage(content=f"Topic: {state['prompt']}\n\nContext:\n{state['context']}"),
        ]
    )
    return {"outline": response.content}


def write_article(state: ArticleState):
    response = llm.invoke(
        [
            SystemMessage(content="Write a short original article from the outline and context."),
            HumanMessage(
                content=f"Topic: {state['prompt']}\n\nContext:\n{state['context']}\n\nOutline:\n{state['outline']}"
            ),
        ]
    )
    return {"article": response.content}


def check_copyright(state: ArticleState):
    response = llm.invoke(
        [
            SystemMessage(content="Reply only YES if there is any copyright issue, otherwise reply NO."),
            HumanMessage(content=state["article"]),
        ]
    )
    return {"has_copyright": response.content.strip().upper().startswith("YES")}


def decide_next(state: ArticleState):
    if state["has_copyright"]:
        return "write_article"
    return END


graph_builder = StateGraph(ArticleState)
graph_builder.add_node("research", research)
graph_builder.add_node("outline", outline)
graph_builder.add_node("write_article", write_article)
graph_builder.add_node("check_copyright", check_copyright)

graph_builder.add_edge(START, "research")
graph_builder.add_edge("research", "outline")
graph_builder.add_edge("outline", "write_article")
graph_builder.add_edge("write_article", "check_copyright")
graph_builder.add_conditional_edges("check_copyright", decide_next)

graph = graph_builder.compile()

prompt = input("Topic of Article: ")
result = graph.invoke({"prompt": prompt})
print("AI:", result["article"])
