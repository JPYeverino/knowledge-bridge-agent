from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime
import asyncio
from anthropic import AsyncAnthropic


@dataclass
class ConnectionSuggestion:
    """Represents a discovered connection between notes across knowledge domains."""
    source_note_title: str
    target_note_title: str
    bridge_concept: str
    reasoning: str
    suggested_action: str
    confidence_score: float  # 0.0 to 1.0
    priority_rank: int
    discovered_at: datetime
    
    def __str__(self) -> str:
        return f"""CONNECTION SUGGESTION:
Source: "{self.source_note_title}" 
Target: "{self.target_note_title}"
Bridge: {self.bridge_concept}
Action: {self.suggested_action}
Confidence: {self.confidence_score:.1f}/1.0"""


@dataclass
class DomainNote:
    """Note with identified knowledge domain for cross-domain analysis."""
    title: str
    content: str
    domain: str
    age_days: int
    
    @classmethod
    def from_note(cls, note, domain: str = "unknown"):
        """Convert a regular Note to a DomainNote."""
        return cls(
            title=note.filename,
            content=note.content,
            domain=domain,
            age_days=note.age_in_days()
        )


class ConnectionAgent:
    """Autonomous agent that discovers cross-domain connections using Claude API."""
    
    def __init__(self, api_key: str):
        self.client = AsyncAnthropic(api_key=api_key)
        self.min_confidence_threshold = 0.6
        
    async def discover_connections(
        self, 
        dormant_notes: List[DomainNote],
        permanent_notes: List[DomainNote],
        max_suggestions: int = 5
    ) -> List[ConnectionSuggestion]:
        """
        Discover meaningful cross-domain connections between dormant and permanent notes.
        
        Args:
            dormant_notes: Notes that haven't been processed into permanent knowledge
            permanent_notes: Established knowledge base notes
            max_suggestions: Maximum number of connection suggestions to return
            
        Returns:
            List of connection suggestions, ranked by priority
        """
        all_connections = []
        
        # Analyze each dormant note against all permanent notes
        for dormant in dormant_notes:
            connections = await self._find_connections_for_note(dormant, permanent_notes)
            all_connections.extend(connections)
        
        # Filter by confidence threshold and prioritize
        high_quality_connections = [
            conn for conn in all_connections 
            if conn.confidence_score >= self.min_confidence_threshold
        ]
        
        # Sort by confidence score and limit results
        high_quality_connections.sort(key=lambda x: x.confidence_score, reverse=True)
        
        # Assign priority ranks
        for i, connection in enumerate(high_quality_connections[:max_suggestions]):
            connection.priority_rank = i + 1
            
        return high_quality_connections[:max_suggestions]
    
    async def _find_connections_for_note(
        self, 
        dormant_note: DomainNote, 
        permanent_notes: List[DomainNote]
    ) -> List[ConnectionSuggestion]:
        """Find connections between one dormant note and all permanent notes."""
        connections = []
        
        for permanent in permanent_notes:
            # Skip same-domain connections (we want cross-domain bridges)
            if dormant_note.domain == permanent.domain:
                continue
                
            connection = await self._analyze_connection(dormant_note, permanent)
            if connection:
                connections.append(connection)
        
        return connections
    
    async def _analyze_connection(
        self, 
        source: DomainNote, 
        target: DomainNote
    ) -> Optional[ConnectionSuggestion]:
        """Use Claude API to analyze potential connection between two notes."""
        
        prompt = self._build_connection_analysis_prompt(source, target)
        
        try:
            response = await self.client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=1000,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )
            
            # Parse Claude's response into a ConnectionSuggestion
            return self._parse_connection_response(response.content[0].text, source, target)
            
        except Exception as e:
            print(f"Error analyzing connection: {e}")
            return None
    
    def _build_connection_analysis_prompt(self, source: DomainNote, target: DomainNote) -> str:
        """Build prompt for Claude to analyze conceptual connections."""
        return f"""You are an expert at finding meaningful conceptual bridges between different knowledge domains. 

Analyze these two notes for potential cross-domain connections:

SOURCE NOTE ({source.domain}):
Title: {source.title}
Content: {source.content[:500]}...

TARGET NOTE ({target.domain}):
Title: {target.title}  
Content: {target.content[:500]}...

TASK: Identify if there is a meaningful conceptual bridge between these domains.

REQUIREMENTS:
- Look for deep conceptual relationships, NOT superficial keyword matches
- Explain WHY the connection is meaningful in both domains
- The connection should be surprising but legitimate
- Quality bar: "I wouldn't have made this connection myself, but it makes sense"

RESPONSE FORMAT (only if you find a meaningful connection):
BRIDGE_CONCEPT: [One sentence describing the conceptual bridge]
REASONING: [2-3 sentences explaining why this connection is meaningful in both domains]
ACTION: [Specific suggestion for how to integrate these insights]
CONFIDENCE: [0.0-1.0 score for connection strength/meaningfulness]

If no meaningful connection exists, respond with: NO_CONNECTION"""
    
    def _parse_connection_response(
        self, 
        response: str, 
        source: DomainNote, 
        target: DomainNote
    ) -> Optional[ConnectionSuggestion]:
        """Parse Claude's response into a ConnectionSuggestion object."""
        
        if "NO_CONNECTION" in response:
            return None
            
        try:
            lines = response.strip().split('\n')
            bridge_concept = ""
            reasoning = ""
            action = ""
            confidence = 0.0
            
            for line in lines:
                if line.startswith("BRIDGE_CONCEPT:"):
                    bridge_concept = line.split(":", 1)[1].strip()
                elif line.startswith("REASONING:"):
                    reasoning = line.split(":", 1)[1].strip()
                elif line.startswith("ACTION:"):
                    action = line.split(":", 1)[1].strip()
                elif line.startswith("CONFIDENCE:"):
                    confidence_str = line.split(":", 1)[1].strip()
                    confidence = float(confidence_str)
            
            if bridge_concept and reasoning and confidence > 0:
                return ConnectionSuggestion(
                    source_note_title=source.title,
                    target_note_title=target.title,
                    bridge_concept=bridge_concept,
                    reasoning=reasoning,
                    suggested_action=action,
                    confidence_score=confidence,
                    priority_rank=0,  # Will be set later during ranking
                    discovered_at=datetime.now()
                )
                
        except Exception as e:
            print(f"Error parsing connection response: {e}")
            
        return None