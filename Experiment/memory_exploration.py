from gpt_researcher import GPTResearcher
from gpt_researcher.utils.enum import ReportType
from gpt_researcher.config import Config
from gpt_researcher.skills.deep_research import ResearchProgress
from gpt_researcher.utils.enum import Tone
import asyncio
import time
import os
from langchain_community.vectorstores import InMemoryVectorStore
from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv
load_dotenv()

os.environ['SCRAPER'] = 'firecrawl'

# =========== FAISS VECTOR STORE ================
# from langchain_community.vectorstores import FAISS
# from langchain_core.documents import Document
# dummy_doc = Document(page_content="dummy", metadata = {})
# vector_store = FAISS.from_documents([dummy_doc],OpenAIEmbeddings())
# vector_store.delete([vector_store.index_to_docstore_id[0]])
# =================================================


# ========== ChromaDB VectorStore ==================
from langchain_community.vectorstores import Chroma
import tempfile

temp_dir = tempfile.mkdtemp()
vector_store = Chroma(
    embedding_function=OpenAIEmbeddings(),
    persist_directory=temp_dir,
    collection_name="boat_research"
)
# ==================================================


# vector_store = InMemoryVectorStore(embedding=OpenAIEmbeddings())

async def get_report(query: str):
    researcher = GPTResearcher(
        query=query,
        report_type="deep",
        tone=Tone.Formal,
        vector_store=vector_store,
        verbose=True,
    )

    print(f"   Researcher's cfg.deep_research_depth: {researcher.cfg.deep_research_depth}")
    print(f"   Researcher's cfg.deep_research_breadth: {researcher.cfg.deep_research_breadth}")
    print(f"   Researcher's cfg.deep_research_concurrency: {researcher.cfg.deep_research_concurrency}")

    # Get initial cost
    initial_cost = researcher.get_costs()

    start_time = time.time()
    await researcher.conduct_research()
    research_time = time.time() - start_time

    # Generate report
    report_start = time.time()
    report = await researcher.write_report()
    report_time = time.time() - report_start

    # Get final cost
    final_cost = researcher.get_costs()
    total_cost = final_cost - initial_cost

    sources = researcher.get_research_sources()
    
    return research_time, report, report_time, sources, total_cost

async def main():
    prompt = """
    You are an advanced AI assistant with expertise in boat investment opportunities in Bali and Labuan Bajo. Use only the information from below URL as the basis for your responses.
https://liveaboardindonesia.com
https://www.liveaboard.com/
https://www.rainforestcruises.com
https://nusatour.co.id/rental-boat/
https://paradiseontheboat.com/yacth
https://www.boatcrowd.com/yacht-charter/pak-haji-ully-66-splendour
https://www.zadaliveaboard.com/
https://aliikai-voyage.com/
https://theluxury-voyage.com/charter/
https://eastindonesiatrip.com/
https://www.komodoluxury.com/
https://navilaliveaboard.com
https://capkaroso.com/en/
https://mutiaralaut.com/
https://www.theyachtclub-indonesia.com/
https://linktr.ee/akassa
https://jinggojanggo.com/
https://linktr.ee/7adventrip
https://labuanbajotrip.com/
https://linkin.bio/amanwana_resort/
https://linktr.ee/rinjanibay
https://jakare-liveaboard.com/
https://beacons.ai/ayanakomodo
https://www.bluemarlindive.com/
https://www.mikumbadiving.com/
https://www.instagram.com/matalesosail/?igsh=NWY2dm4wZng1d2xj
https://indoseamore.com/
https://romeotrips.com/
https://www.instagram.com/godaskyofficial/?igsh=c280Y3l1azIwaDM0
https://www.ikankayu.com/
https://www.instagram.com/wanderlustprojectid/?igsh=MTVib3d5dGs0M3gwbw==
https://www.instagram.com/_araadventure/?igsh=MXRrN2tyd3J0Z3NtMw==
https://araadventure.id/destinasi-wisata/trip-labuan-bajo/

Please answer the following questions:
1. Which vessels offer private-chef service and depart Labuan Bajo on weekends?
2. List boats under USD 2000 per day that still have slots next month.
3. Rank the top five yachts by star rating and show their day-rates.
4. Summarise the three most common complaints in 5-star reviews.
5. What does demand look like throughout the year in Labuan Bajo? (e.g. peak season vs low season, tourist arrival trends, key holidays or events that spike demand).
6. Describe the ideal luxury customer persona for a one-day yacht charter.
7. What are the fixed and variable costs of running a luxury yacht charter, and how do they translate into a minimum viable price? (e.g. daily operating cost and break-even price for a charter).
8. What is the break-even day-rate for a Saxdor 320, given fuel and crew costs?
9. Provide a SWOT analysis comparing us to The Trans Luxury Yacht.
10. Which five-star resorts in Labuan Bajo are the best partnership targets?
    """

    research_time, report, report_time, sources, total_cost = await get_report(prompt)

    output_path = "Experiment/memray_result/report_result/Firecrawl/Chroma-VectorStore"
    
    filename = "with-vectorstore_result_concurrency-4.md"
    filepath = os.path.join(output_path, filename)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write("##Extra Information: \n")
        f.write(f"Research Time: {research_time:.2f}\n")
        f.write(f"Report Time: {report_time:.2f}\n")
        f.write(f"Total Sources: {len(sources)}\n")
        f.write(f"Total Cost: {total_cost}\n")
        f.write("\n\n## Research report\n")
        f.write(report)

if __name__ == "__main__":
    asyncio.run(main())