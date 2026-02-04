import os
import sys
import re
from crewai import Crew, Task, Agent
from crewai_tools import SerperDevTool, FileReadTool
from langchain_google_genai import ChatGoogleGenerativeAI
from pypdf import PdfReader
from dotenv import load_dotenv

os.environ["CREWAI_TELEMETRY_OPT_OUT"] = "true"
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(CURRENT_DIR, '.env'))


def run_agent_logic(target_city, target_niche, radius, cv_file, style_file):
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY mangler i din .env fil!")

    # BRUGER GEMINI 3.0 SOM ØNSKET
    llm = ChatGoogleGenerativeAI(
        model="gemini-3-pro-preview",
        google_api_key=api_key,
        temperature=0.3
    )

    def save_and_read(uploaded_file, name):
        path = os.path.join(CURRENT_DIR, f"temp_{name}.pdf")
        with open(path, "wb") as f: f.write(uploaded_file.getbuffer())
        text = "".join([p.extract_text() for p in PdfReader(path).pages])
        if os.path.exists(path): os.remove(path)
        return text

    cv_text = save_and_read(cv_file, "cv")
    style_text = save_and_read(style_file, "style")

    cv_path = os.path.join(CURRENT_DIR, "cv_current.txt")
    style_path = os.path.join(CURRENT_DIR, "style_current.txt")
    with open(cv_path, "w", encoding="utf-8") as f:
        f.write(cv_text)
    with open(style_path, "w", encoding="utf-8") as f:
        f.write(style_text)

    search_tool = SerperDevTool()
    cv_tool = FileReadTool(file_path=cv_path)
    style_tool = FileReadTool(file_path=style_path)

    analyst = Agent(
        role="Canva Style Specialist",
        goal="Analyser tonen i eksemplet for at genskabe din ambitiøse profil.",
        backstory="Du forstår hvordan man omsætter data til kommerciel værdi baseret på brugerens Master i BI.",
        tools=[style_tool], llm=llm
    )

    writer = Agent(
        role="Copywriter",
        goal="Skriv indhold til en 2-delt Canva-skabelon (Hovedtekst og Sidebar).",
        backstory="Du fokuserer på de tekniske skills som SQL, Power BI og Python.",
        tools=[cv_tool], llm=llm
    )

    t1 = Task(description=f"Find job i {target_city} (+{radius}km) indenfor {target_niche}.",
              expected_output="Jobdetaljer + LINK.", agent=analyst, tools=[search_tool])

    t2 = Task(
        description="""Skriv ansøgningen baseret på stilen i eksemplet.
        VIGTIGT: Brug præcis disse tags til opdeling:
        VIRKSOMHED: [Navn]
        LINK: [URL]
        START_HOVED
        (Her skriver du den lange motiverede tekst)
        SLUT_HOVED
        START_SIDEBAR
        (Her skriver du 4-5 skarpe bullets med kompetencer)
        SLUT_SIDEBAR""",
        expected_output="Tekst formateret med START/SLUT tags.",
        agent=writer, context=[t1]
    )

    crew = Crew(agents=[analyst, writer], tasks=[t1, t2])
    result = str(crew.kickoff())

    for f in [cv_path, style_path]:
        if os.path.exists(f): os.remove(f)
    return result