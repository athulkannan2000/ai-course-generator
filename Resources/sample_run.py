"""
End-to-End Course Generation Demo
==================================

Demonstrates the complete AI-powered course generation pipeline.

Usage:
    python sample_run.py

This script:
1. Initializes the orchestration engine
2. Submits a course generation request
3. Executes all 5 AI agents in coordinated workflow
4. Displays the final course output
"""

import sys
import json
from pathlib import Path

# Add parent directory to path for imports
parent_dir = Path(__file__).parent.parent
sys.path.insert(0, str(parent_dir))

from Resources.orchestration.mock_orchestrator import get_orchestrator
from Resources.frontend.mock_web_interface import create_mock_interface


def print_section(title: str, char: str = "="):
    """Print formatted section header."""
    print(f"\n{char * 70}")
    print(f" {title}")
    print(f"{char * 70}\n")


def display_curriculum(curriculum: dict):
    """Display curriculum summary."""
    print(f"📚 Title: {curriculum.get('title')}")
    print(f"   Target: {curriculum.get('target_audience')}")
    print(f"   Duration: {curriculum.get('estimated_duration_minutes')} minutes")
    print(f"   Coherence Score: {curriculum.get('coherence_score')}/5.0")
    print(f"\n   Modules:")
    for module in curriculum.get('modules', []):
        print(f"     {module['id']}. {module['title']} ({module.get('duration_seconds', 0)}s)")


def display_script_summary(script: dict):
    """Display script generation summary."""
    print(f"📝 Total Word Count: {script.get('total_word_count')}")
    print(f"   Estimated Duration: {script.get('total_estimated_duration_seconds')}s")
    print(f"   Tone: {script.get('tone_analysis')}")
    print(f"   Safety Check: {'✓ PASSED' if script.get('content_safety_scan', {}).get('passed') else '✗ FAILED'}")
    
    print(f"\n   Module Scripts:")
    for module in script.get('modules', []):
        readability = module.get('readability_score', {})
        print(f"     {module['module_id']}. {module['title']}")
        print(f"        Words: {module['word_count']}, FK Grade: {readability.get('flesch_kincaid_grade', 'N/A')}")


def display_fact_check(fact_check: dict):
    """Display fact-checking results."""
    print(f"✓ Claims Verified: {fact_check.get('claims_verified')}/{fact_check.get('total_claims_extracted')}")
    print(f"   Pass Rate: {fact_check.get('overall_pass_rate', 0) * 100:.1f}%")
    print(f"   Flagged Claims: {fact_check.get('claims_flagged')}")
    
    quality = fact_check.get('quality_assessment', {})
    print(f"   Accuracy: {quality.get('factual_accuracy')}")
    print(f"   Auto-Approve: {'Yes' if quality.get('auto_approve') else 'No (manual review needed)'}")
    
    # Show flagged claims
    flagged = [v for v in fact_check.get('validation_results', []) 
               if v.get('verification_status') == 'FLAGGED']
    if flagged:
        print(f"\n   ⚠️  Flagged Claims:")
        for claim in flagged:
            print(f"      • \"{claim['claim_text'][:60]}...\"")
            print(f"        Confidence: {claim['confidence_score']}, Reason: {claim.get('flag_reason')}")


def display_images(images: dict):
    """Display image sourcing results."""
    print(f"🖼️  Images Sourced: {images.get('images_sourced')}")
    print(f"   API Success Rate: {images.get('api_success_rate', 0) * 100:.1f}%")
    print(f"   Fallbacks Used: {images.get('fallbacks_triggered')}")
    
    compliance = images.get('license_compliance_check', {})
    print(f"   License Compliance: {'✓ VALID' if compliance.get('all_licenses_valid') else '✗ ISSUES'}")
    
    print(f"\n   Image Details:")
    for img in images.get('images', []):
        print(f"     • Module {img['module_id']}: {img['description'][:50]}...")
        print(f"       Source: {img['source_api']}, Relevance: {img['relevance_score']}")


def display_audio(audio: dict):
    """Display audio generation results."""
    print(f"🎙️  Audio Segments: {len(audio.get('audio_segments', []))}")
    print(f"   Total Duration: {audio.get('total_duration_seconds')}s")
    print(f"   Average MOS: {audio.get('average_mos')}/5.0")
    print(f"   Voice: {audio.get('voice_id')}")
    
    cost = audio.get('cost_estimate', {})
    print(f"   Cost: ${cost.get('total_cost_usd', 0):.4f}")
    
    print(f"\n   Segment Details:")
    for segment in audio.get('audio_segments', []):
        quality = segment.get('quality_metrics', {})
        print(f"     • Module {segment['module_id']}: {segment['duration_seconds']}s")
        print(f"       MOS: {quality.get('predicted_mos')}, WER: {quality.get('wer_estimate')}")


def display_final_course(final_course: dict):
    """Display final course summary."""
    print(f"🎓 Course ID: {final_course.get('course_id')}")
    print(f"   Title: {final_course.get('title')}")
    print(f"   URL: {final_course.get('access_url')}")
    
    metadata = final_course.get('metadata', {})
    print(f"\n   Metadata:")
    print(f"     • Total Words: {metadata.get('total_word_count')}")
    print(f"     • Total Images: {metadata.get('total_images')}")
    print(f"     • Audio Duration: {metadata.get('total_audio_duration_seconds')}s")
    print(f"     • Quality Score: {metadata.get('quality_score', 0):.2f}")
    print(f"     • Quality Gates: {'✓ PASSED' if metadata.get('quality_gates_passed') else '✗ FAILED'}")


def display_performance(performance: dict):
    """Display performance metrics."""
    print(f"⚡ Total Time: {performance.get('total_pipeline_time_ms')}ms")
    print(f"   SLA Target: {performance.get('sla_target_ms')}ms")
    print(f"   Within SLA: {'✓ YES' if performance.get('within_sla') else '✗ NO'}")
    print(f"   Buffer: {performance.get('buffer_remaining_ms')}ms")
    
    print(f"\n   Breakdown:")
    breakdown = performance.get('breakdown', {})
    for stage, time_ms in breakdown.items():
        print(f"     • {stage}: {time_ms}ms")


def main():
    """Run end-to-end course generation demo."""
    
    print_section("AI-POWERED COURSE GENERATION PLATFORM - DEMO", "=")
    
    print("Initializing system components...")
    orchestrator = get_orchestrator()
    web_interface = create_mock_interface(orchestrator)
    print("✓ System ready\n")
    
    # === Test Case 1: Photosynthesis ===
    print_section("TEST CASE: Photosynthesis for 12-year-olds")
    
    user_prompt = "Explain photosynthesis to a 12-year-old in 5 minutes."
    
    print(f"User Prompt: \"{user_prompt}\"")
    print(f"Difficulty: beginner")
    print(f"Duration: 5 minutes")
    print(f"Voice: bella (female, friendly)")
    print(f"\nSubmitting request...\n")
    
    # Submit request
    response = web_interface.submit_course_request(
        user_prompt=user_prompt,
        difficulty="beginner",
        duration_minutes=5,
        voice="bella",
        language="en"
    )
    
    if response.get("status") != "accepted":
        print(f"✗ Request failed: {response.get('error')}")
        return
    
    print(f"✓ Request accepted: {response.get('course_id')}\n")
    
    # Get full result
    result = response.get("result", {})
    
    # === Display Agent Outputs ===
    
    print_section("AGENT OUTPUTS", "-")
    
    print("\n1. CURRICULUM PLANNER")
    print("-" * 40)
    display_curriculum(result.get('curriculum', {}))
    
    print("\n\n2. SCRIPT WRITER")
    print("-" * 40)
    display_script_summary(result.get('script', {}))
    
    print("\n\n3. FACT-CHECKER")
    print("-" * 40)
    display_fact_check(result.get('fact_check', {}))
    
    print("\n\n4. IMAGE FETCHER")
    print("-" * 40)
    display_images(result.get('images', {}))
    
    print("\n\n5. AUDIO AGENT")
    print("-" * 40)
    display_audio(result.get('audio', {}))
    
    # === Display Final Course ===
    
    print_section("FINAL COURSE OUTPUT")
    display_final_course(result.get('final_course', {}))
    
    # === Display Performance ===
    
    print_section("PERFORMANCE METRICS")
    display_performance(result.get('performance_summary', {}))
    
    # === Sample Module Content ===
    
    print_section("SAMPLE MODULE CONTENT")
    final_course = result.get('final_course', {})
    if final_course.get('modules'):
        module = final_course['modules'][0]
        print(f"Module {module['order']}: {module['title']}\n")
        print(f"Script:\n{module['content']['text'][:300]}...\n")
        print(f"Audio: {module['content']['audio_url']}")
        if module['content']['images']:
            print(f"Images: {len(module['content']['images'])} included")
    
    # === Export to JSON ===
    
    print_section("EXPORT")
    
    output_file = "course_generation_output.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f"✓ Full output exported to: {output_file}")
    
    # === Generate HTML ===
    
    html_output = web_interface.render_course_html(result.get('course_id'))
    html_file = "course_output.html"
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(html_output)
    
    print(f"✓ HTML course exported to: {html_file}")
    
    # === Summary ===
    
    print_section("EXECUTION SUMMARY", "=")
    
    print(f"✓ Course Generation: SUCCESS")
    print(f"✓ All 5 Agents: OPERATIONAL")
    print(f"✓ Quality Gates: {'PASSED' if result.get('final_course', {}).get('metadata', {}).get('quality_gates_passed') else 'FAILED'}")
    print(f"✓ Performance: {'WITHIN SLA' if result.get('performance_summary', {}).get('within_sla') else 'EXCEEDED SLA'}")
    print(f"\nTotal Time: {result.get('performance_summary', {}).get('total_pipeline_time_ms')}ms / 10000ms")
    print(f"Course ID: {result.get('course_id')}")
    
    print("\n" + "=" * 70)
    print(" Demo Complete! Check the exported files for full details.")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
