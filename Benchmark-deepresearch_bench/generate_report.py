import asyncio
import json
import os
import re
from dotenv import load_dotenv
from gpt_researcher import GPTResearcher
from gpt_researcher.utils.enum import ReportType, Tone

# Load environment variables
load_dotenv()

os.environ['SCRAPER'] = 'firecrawl'

def clean_markdown_wrapper(report_text):
    """Remove markdown code block wrappers from the report"""
    # Remove starting ```markdown or ``` at the beginning
    cleaned = re.sub(r'^```(?:markdown)?\s*\n?', '', report_text, flags=re.MULTILINE)
    # Remove ending ``` at the end
    cleaned = re.sub(r'\n?```\s*$', '', cleaned, flags=re.MULTILINE)
    return cleaned.strip()

async def generate_research_report(query_data):
    """Generate a research report for a single query"""
    try:
        # Initialize the researcher with deep research report type
        researcher = GPTResearcher(
            query=query_data["prompt"],
            report_type="deep",
            tone=Tone.Formal,
            verbose=True
        )
        
        # Conduct research
        await researcher.conduct_research()
        
        # Generate the report
        report = await researcher.write_report()
        
        cleaned_report = clean_markdown_wrapper(report)
        # Format the result according to your specification
        result = {"id": query_data["id"],"prompt": query_data["prompt"], "article": cleaned_report}
        
        print(f"✅ Completed query {query_data['id']}")
        return result
        
    except Exception as e:
        print(f"❌ Error processing query {query_data['id']}: {str(e)}")
        # Return a result with error information
        return {
            "id": query_data["id"],
            "prompt": query_data["prompt"],
            "article": f"Error generating report: {str(e)}"
        }

async def process_all_queries():
    """Process all queries from the benchmark file"""
    
    # Read the benchmark queries
    queries_file = "/Users/anthonygillesr/assafelovic_GPTR/gpt-researcher/Benchmark-deepresearch_bench/cruise_prompt/query.jsonl"
    
    queries = []
    with open(queries_file, 'r', encoding='utf-8') as f:
        count = 1
        for line in f:
            if count >= 1 and count <= 5:
                query_data = json.loads(line.strip())
                queries.append(query_data)
            count+=1
    
    print(f"📝 Found {len(queries)} queries to process")
    
    # Create output directory if it doesn't exist
    os.makedirs("generate-report_outputs_cruise", exist_ok=True)
    
    # Process queries and write results to JSONL file
    output_file = "generate-report_outputs_cruise/deep_research_results_batch-1-5.jsonl"

    # test
    # queries = [{"id": 100, "topic": "Social Life", "language": "en", "prompt": "Write a paper to discuss the influence of AI interaction on interpersonal relations, considering AI's potential to fundamentally change how and why individuals relate to each other."}]

    
    with open(output_file, 'w', encoding='utf-8') as out_f:
        for i, query_data in enumerate(queries, 1):
            print(f"\n🔄 Processing query {i}/{len(queries)}: {query_data['id']}")
            print(f"Topic: {query_data.get('topic', 'N/A')}")
            print(f"Language: {query_data.get('language', 'N/A')}")
            print(f"Query: {query_data['prompt'][:100]}...")
            
            # Generate report for this query
            result = await generate_research_report(query_data)
            
            # Write result to JSONL file immediately (streaming approach)
            out_f.write(json.dumps(result, ensure_ascii=False) + '\n')
            out_f.flush()  # Ensure data is written immediately
            
            
            print(f"💾 Saved result for query {query_data['id']}")
            if i < len(queries):
                print("⏳ Waiting 3 minutes to respect Tavily rate limits...")
                await asyncio.sleep(180)  # 3 minutes between queries
    
    print(f"\n🎉 All queries processed! Results saved to: {output_file}")

if __name__ == "__main__":
    # Run the async function
    asyncio.run(process_all_queries())