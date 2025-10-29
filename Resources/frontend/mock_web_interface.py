"""
Mock Web Interface
==================

Simulates frontend user interactions and API endpoints.

Tech Stack (Simulated):
- React 18 + TypeScript (represented as Python API)
- WebSocket for progress updates
- REST API for course generation
"""

from typing import Dict, Any
import json


class MockWebInterface:
    """
    Simulates web frontend interactions.
    
    Provides methods that would normally be HTTP endpoints:
    - submit_course_request()
    - get_course_status()
    - retrieve_course()
    """
    
    def __init__(self, orchestrator):
        self.orchestrator = orchestrator
        self.active_sessions = {}
        
    def submit_course_request(self, user_prompt: str,
                             difficulty: str = "beginner",
                             duration_minutes: int = 5,
                             voice: str = "bella",
                             language: str = "en") -> Dict[str, Any]:
        """
        Simulates: POST /api/v1/course/generate
        
        Input:
            {
                "prompt": "Explain photosynthesis",
                "difficulty": "beginner",
                "duration_minutes": 5,
                "preferences": {"voice": "bella", "language": "en"}
            }
        
        Output:
            {
                "status": "accepted",
                "task_id": "task_abc123",
                "websocket_url": "wss://api.../status/task_abc123"
            }
        """
        # Validate input
        if not user_prompt or len(user_prompt.strip()) == 0:
            return {
                "status": "error",
                "error": "Prompt cannot be empty",
                "code": 400
            }
        
        if duration_minutes < 1 or duration_minutes > 30:
            return {
                "status": "error",
                "error": "Duration must be between 1-30 minutes",
                "code": 400
            }
        
        # Prepare request
        preferences = {
            "voice": voice,
            "language": language,
            "age": 12  # Default
        }
        
        # Submit to orchestrator (synchronous in mock, async in production)
        result = self.orchestrator.generate_course(
            prompt=user_prompt,
            difficulty=difficulty,
            duration_minutes=duration_minutes,
            preferences=preferences
        )
        
        # Store in session
        course_id = result.get("course_id")
        self.active_sessions[course_id] = result
        
        return {
            "status": "accepted" if result.get("status") == "SUCCESS" else "failed",
            "task_id": course_id,
            "course_id": course_id,
            "websocket_url": f"wss://api.mockplatform.com/status/{course_id}",
            "result": result  # In mock, return immediately; in production, poll via WS
        }
    
    def get_course_status(self, course_id: str) -> Dict[str, Any]:
        """
        Simulates: GET /api/v1/course/status/{course_id}
        
        Output:
            {
                "course_id": "crs_...",
                "status": "SUCCESS" | "IN_PROGRESS" | "FAILED",
                "progress": 100,
                "stages_completed": ["curriculum", "script", "audio"]
            }
        """
        if course_id not in self.active_sessions:
            return {
                "status": "not_found",
                "error": "Course not found",
                "code": 404
            }
        
        result = self.active_sessions[course_id]
        
        return {
            "course_id": course_id,
            "status": result.get("status", "UNKNOWN"),
            "progress": 100 if result.get("status") == "SUCCESS" else 0,
            "stages_completed": ["curriculum", "script", "fact_check", "images", "audio", "aggregator"],
            "performance_summary": result.get("performance_summary", {})
        }
    
    def retrieve_course(self, course_id: str) -> Dict[str, Any]:
        """
        Simulates: GET /api/v1/course/{course_id}
        
        Returns full course data.
        """
        if course_id not in self.active_sessions:
            return {
                "status": "not_found",
                "error": "Course not found",
                "code": 404
            }
        
        return self.active_sessions[course_id]
    
    def list_courses(self, user_id: str = "demo_user") -> Dict[str, Any]:
        """
        Simulates: GET /api/v1/courses
        
        Returns list of user's generated courses.
        """
        return {
            "user_id": user_id,
            "total_courses": len(self.active_sessions),
            "courses": [
                {
                    "course_id": cid,
                    "title": data.get("final_course", {}).get("title", "Untitled"),
                    "created_at": data.get("generated_at"),
                    "duration_minutes": data.get("final_course", {}).get("duration_minutes", 0)
                }
                for cid, data in self.active_sessions.items()
            ]
        }
    
    def render_course_html(self, course_id: str) -> str:
        """
        Simulates: Render course as HTML
        
        In production: Jinja2 templates + Tailwind CSS
        """
        if course_id not in self.active_sessions:
            return "<html><body><h1>Course not found</h1></body></html>"
        
        result = self.active_sessions[course_id]
        final_course = result.get("final_course", {})
        
        # Generate simple HTML representation
        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{final_course.get('title', 'Course')}</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }}
        h1 {{ color: #2c3e50; }}
        .module {{ margin: 30px 0; padding: 20px; background: #f8f9fa; border-radius: 8px; }}
        .module h2 {{ color: #34495e; }}
        img {{ max-width: 100%; border-radius: 4px; }}
        audio {{ width: 100%; margin: 10px 0; }}
        .attribution {{ font-size: 0.8em; color: #7f8c8d; }}
    </style>
</head>
<body>
    <h1>{final_course.get('title', 'Course')}</h1>
    <p><strong>Duration:</strong> {final_course.get('duration_minutes', 0)} minutes</p>
    <p><strong>Difficulty:</strong> {final_course.get('difficulty', 'beginner').title()}</p>
    <hr>
"""
        
        # Add modules
        for module in final_course.get('modules', []):
            html += f"""
    <div class="module">
        <h2>Module {module['order']}: {module['title']}</h2>
        <p>{module['content']['text']}</p>
"""
            
            # Add audio
            if module['content'].get('audio_url'):
                html += f"""
        <audio controls>
            <source src="{module['content']['audio_url']}" type="audio/mpeg">
            Your browser does not support audio playback.
        </audio>
"""
            
            # Add images
            for img in module['content'].get('images', []):
                html += f"""
        <img src="{img['url']}" alt="{img['alt_text']}" />
        <p class="attribution">{img['attribution']}</p>
"""
            
            html += "    </div>\n"
        
        html += """
</body>
</html>
"""
        return html


def create_mock_interface(orchestrator) -> MockWebInterface:
    """Factory function to create web interface."""
    return MockWebInterface(orchestrator)
