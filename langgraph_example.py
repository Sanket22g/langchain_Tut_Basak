from typing import Literal, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import END, START, StateGraph

load_dotenv()

llm = ChatGroq(model="openai/gpt-oss-120b")


# 1. Shared state passed between nodes
class ArticleState(TypedDict):
    topic: str
    research: str
    outline: str
    article: str
    copyright_ok: bool
    copyright_feedback: str
    revisions: int


# 2. Nodes
def research_node(state: ArticleState):
    print("[Research] Gathering key points...")
    response = llm.invoke(
        [
            SystemMessage(content="You are a concise researcher. List 4-5 key factual points."),
            HumanMessage(content=f"Research topic: {state['topic']}"),
        ]
    )
    return {"research": response.content}


def outline_node(state: ArticleState):
    print("[Outline] Creating article structure...")
    response = llm.invoke(
        [
            SystemMessage(content="Create a short, clear 3-section article outline."),
            HumanMessage(content=f"Topic: {state['topic']}\n\nResearch:\n{state['research']}"),
        ]
    )
    return {"outline": response.content}


def write_article_node(state: ArticleState):
    revisions = state.get("revisions", 0)
    feedback = state.get("copyright_feedback", "")
    print(f"[Write Article] Drafting article (attempt {revisions + 1})...")

    prompt = f"Topic: {state['topic']}\n\nOutline:\n{state['outline']}"
    if feedback:
        prompt += f"\n\nRewrite to avoid any copyright issues noted here:\n{feedback}"

    response = llm.invoke(
        [
            SystemMessage(content="Write a short, original 3-paragraph article based on the outline."),
            HumanMessage(content=prompt),
        ]
    )
    return {"article": response.content, "revisions": revisions + 1}


def check_copyright_node(state: ArticleState):
    print("[Check Copyright] Reviewing article for originality...")
    response = llm.invoke(
        [
            SystemMessage(
                content=(
                    "Review this article for copyright/plagiarism risk (e.g. copied slogans, lyrics, "
                    "or verbatim copyrighted passages). Reply starting with 'OK:' if original, "
                    "or 'FOUND:' followed by what to rewrite."
                )
            ),
            HumanMessage(content=state["article"]),
        ]
    )
    verdict = response.content.strip()
    is_ok = not verdict.upper().startswith("FOUND:")
    return {
        "copyright_ok": is_ok,
        "copyright_feedback": "" if is_ok else verdict,
    }


# 3. Conditional edge decides next node
def route_after_copyright(state: ArticleState) -> Literal["write_article", "__end__"]:
    if not state["copyright_ok"] and state.get("revisions", 0) < 3:
        print("[Edge] Found copyright concern -> routing back to Write Article")
        return "write_article"
    print("[Edge] Copyright clear -> routing to End")
    return END


# 4. Build graph (Nodes + Edges)
graph_builder = StateGraph(ArticleState)
graph_builder.add_node("research", research_node)
graph_builder.add_node("outline", outline_node)
graph_builder.add_node("write_article", write_article_node)
graph_builder.add_node("check_copyright", check_copyright_node)

graph_builder.add_edge(START, "research")
graph_builder.add_edge("research", "outline")
graph_builder.add_edge("outline", "write_article")
graph_builder.add_edge("write_article", "check_copyright")
graph_builder.add_conditional_edges(
    "check_copyright",
    route_after_copyright,
    {
        "write_article": "write_article",
        END: END,
    },
)

graph = graph_builder.compile()

# 5. Run the workflow
topic = input("Topic of Article: ").strip()
result = graph.invoke({"topic": topic, "revisions": 0})
print("\n--- Final Article ---\n")
print(result["article"])
