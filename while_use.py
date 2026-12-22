from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_groq import ChatGroq

load_dotenv()

llm = ChatGroq(model="openai/gpt-oss-120b")

messages = [
    SystemMessage(content="You are a helpful assistant."),
]

while True:
    prompt = input("You: ").strip()
    if prompt.lower() in ("exit", "quit"):
        break
    if not prompt:
        continue

    messages.append(HumanMessage(content=prompt))

    print("AI: ", end="", flush=True)
    full_response = ""
    for chunk in llm.stream(messages):
        print(chunk.content, end="", flush=True)
        full_response += chunk.content
    print()

    messages.append(AIMessage(content=full_response))
