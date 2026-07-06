'''
This is a goal-based agent system, with iterative self-valuation. 
Ambiguous or non-exist question will trigger the conditional logic.

Goal: Produce a complete, accurate report.

Loop:
    enter question      
        ↓
    search web   <----------------------|
        ↓                               |
    generate summary for each web <-----|---|
        ↓                               |   |
    generate report                     |   |
        ↓                               |   |
    evaluation                          |   |
        ↓                               |   |
    is goal satisfied?                  |   |
        Yes -> END                      |   |
        No -> Decide next action        |   |
                - search again ---------|   |
                - rewrite ------------------|

'''

# What is Anthropic Claude 6 release date and features?

from langgraph.graph.message import add_messages
from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch
from langgraph.graph import END, StateGraph
from typing import List, Dict, TypedDict, Annotated, Literal
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pydantic import BaseModel, Field


class Evaluation(BaseModel):
    decision: Literal["finish", "rewrite", "search_more"]
    reason: str

    missing_information: List[str] = Field(default_factory=list)
    new_search_queries: List[str] = Field(default_factory=list)

class ResearchState(TypedDict):
    messages: Annotated[list, add_messages] #store chat history, add_messages mean add new messages to the list
    query: str
    search_results: List[Dict] | None
    summary: List[Dict] | None
    report: str | None
    review: Evaluation
    next_action: str|None
    iteration: int


llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key="",
    temperature=0.2,
    max_completion_tokens=1024,
    top_p=1,
    stream=False,
    stop=None,
)

evaluator = llm.with_structured_output(Evaluation)


tavily = TavilySearch(
    tavily_api_key="", 
    max_results=2,
    search_depth="advanced",
    )

# search function
def search(state: ResearchState):

    # 2. The state["query"] is replaced with the user input query for the search
    raw_results = tavily.invoke({"query": state["query"]}) 
    results = raw_results.get("results", [])
    
    print(len(results))
    # 3. the results must matched with the state["search_results"] in the ResearchState TypedDict, the results will be append to the ResearchState message list
    # The state is updated to search_results after returning the results.
    return {"search_results": results}

# analyse and summarise the raw results
def analyse(state: ResearchState):
    summaries = []

    for item in state["search_results"]: 
        # Now the state is search_results, the information is extracted from the search_results in ResearchState TypedDict
        content = item.get("content", "")
        url = item.get("url", "")
        query = state.get("query", "")

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=10000,
            chunk_overlap=2000
        )

        chunks = text_splitter.split_text(content)

        for chunk in chunks:

            prompt = f'''
                You are a research assistant.
                Analyse the provided content to extract key insights that answer the user's question.

                Focus on:
                - Main factual information and authoritative sources.
                - Official websites, documents, and publications.
                - Key statistics, dates and verified information
                - Any conflicting information from different sources.

                Provide a detailed analysis highlighting the most relevant findings.

                URL: {url}
                Content: {chunk}
                Question: {query}
                Answer:
                '''
    
            response = llm.invoke(prompt)
            summaries.append({"url": url, "summary": response.content})
            print(len(summaries))

    return {"summary": summaries} # the state is updated to summary


# report
def report(state: ResearchState):
    combined = "\n\n".join(
        f"{item['url']}\n{item['summary']}"
        for item in state["summary"]
    )

    query = state["query"]

    prompt = f"""
            You are a senior research analyst. The following are summaries of research findings from various sources.

            Notes: {combined}

            Write a structured report to answer the question in markdown format with:
            - Overview
            - Key Insights
            - Details of the findings (as detail as possible)
            - Conclusion

            Question: {query}

            """
    
    analyst_response = llm.invoke(prompt)
    print("generating report...")
    return {"report": analyst_response.content}

def review(state:ResearchState):
    prompt = f'''
    Your are a strict research evaluator. 
    Check if the report fully answers the question. 

    Question: {state['query']}
    Report: {state['report']}

    Decide: 
    - finish if complete
    - rewrite if content is fine but unclear
    - search_more if missing information

    Return structured output.
    '''

    evaluation = evaluator.invoke(prompt)

    return {
        "review": evaluation,
        "iteration": state.get('iteration',0)+1
    }

# make it an agent
def route(state:ResearchState):
    print("evaluating report...")
    eval_result = state.get("review")

    if state['iteration']>=3:
        return "finish"
    
    return eval_result.decision



# Build the graph
builder = StateGraph(ResearchState) # start with this state
builder.set_entry_point("search")  # set the entry point to the search node

# build node (match the function name with the node name)
builder.add_node("search", search)
builder.add_node("analyse", analyse)
builder.add_node("report",report)
builder.add_node("review",review)

#link the nodes with edges
builder.add_edge("search", "analyse") # search -> summarise
builder.add_edge("analyse", "report") # summarise -> report
builder.add_edge("report", "review")  # report --> review

builder.add_conditional_edges(        # conditional logic
    "review",
    route,{
        "search_more":"search",
        "finish": END,
        "rewrite": "report"
    }
)

graph = builder.compile()  # compile the graph

