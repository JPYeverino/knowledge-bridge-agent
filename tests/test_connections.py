import pytest
import asyncio
from datetime import datetime
from unittest.mock import Mock, AsyncMock, patch
from src.knowledge_bridge_agent.connections import (
    ConnectionAgent, 
    ConnectionSuggestion, 
    DomainNote
)


class TestDomainNote:
    def test_creates_domain_note_from_regular_note(self):
        # Mock a regular Note object
        mock_note = Mock()
        mock_note.filename = "test.md"
        mock_note.content = "Some content"
        mock_note.age_in_days.return_value = 45
        
        domain_note = DomainNote.from_note(mock_note, "philosophy")
        
        assert domain_note.title == "test.md"
        assert domain_note.content == "Some content"
        assert domain_note.domain == "philosophy"
        assert domain_note.age_days == 45


class TestConnectionSuggestion:
    def test_connection_suggestion_string_format(self):
        suggestion = ConnectionSuggestion(
            source_note_title="Triangle of emptiness",
            target_note_title="System Resilience Patterns",
            bridge_concept="Uncertainty and interdependence management",
            reasoning="Both address designing for uncertainty",
            suggested_action="Consider impermanence principles for incident response",
            confidence_score=0.8,
            priority_rank=1,
            discovered_at=datetime.now()
        )
        
        output = str(suggestion)
        assert "Triangle of emptiness" in output
        assert "System Resilience Patterns" in output
        assert "Confidence: 0.8/1.0" in output


class TestConnectionAgent:
    @pytest.fixture
    def agent(self):
        return ConnectionAgent(api_key="test-key")
    
    @pytest.fixture
    def sample_dormant_notes(self):
        return [
            DomainNote(
                title="Triangle of emptiness",
                content="Understanding how everything is impermanent and interdependent. Buddhist teaching on the three characteristics of existence: impermanence, suffering, and non-self.",
                domain="Buddhist philosophy",
                age_days=180
            ),
            DomainNote(
                title="Meditation on change",
                content="Reflecting on how all things arise and pass away. Nothing remains static.",
                domain="Buddhist philosophy", 
                age_days=120
            )
        ]
    
    @pytest.fixture
    def sample_permanent_notes(self):
        return [
            DomainNote(
                title="System Resilience Patterns",
                content="Microservices must handle cascade failures gracefully. Circuit breakers, bulkheads, and graceful degradation are key patterns for handling uncertainty in distributed systems.",
                domain="Technical leadership",
                age_days=30
            ),
            DomainNote(
                title="Team Communication Strategies",
                content="Effective communication requires adapting to changing team dynamics and project phases. Clear feedback loops and psychological safety.",
                domain="Management",
                age_days=45
            )
        ]

    def test_skips_same_domain_connections(self, agent, sample_dormant_notes, sample_permanent_notes):
        # Add a permanent note in the same domain
        same_domain_permanent = DomainNote(
            title="Buddhist Ethics",
            content="Right speech, right action, right livelihood",
            domain="Buddhist philosophy",
            age_days=60
        )
        permanent_with_same_domain = sample_permanent_notes + [same_domain_permanent]
        
        # Mock the API call to avoid actual Claude requests
        with patch.object(agent, '_analyze_connection', new_callable=AsyncMock) as mock_analyze:
            mock_analyze.return_value = None
            
            async def test_run():
                await agent._find_connections_for_note(
                    sample_dormant_notes[0], 
                    permanent_with_same_domain
                )
                
                # Should only call analyze_connection for cross-domain notes (2 calls)
                # Should NOT call for same-domain Buddhist philosophy note
                assert mock_analyze.call_count == 2
                
                # Verify it only analyzed cross-domain connections
                called_targets = [call[0][1].domain for call in mock_analyze.call_args_list]
                assert "Technical leadership" in called_targets
                assert "Management" in called_targets
                assert "Buddhist philosophy" not in called_targets
            
            asyncio.run(test_run())

    def test_builds_connection_analysis_prompt(self, agent, sample_dormant_notes, sample_permanent_notes):
        source = sample_dormant_notes[0]  # Buddhist philosophy
        target = sample_permanent_notes[0]  # Technical leadership
        
        prompt = agent._build_connection_analysis_prompt(source, target)
        
        # Check that prompt contains key elements
        assert "Triangle of emptiness" in prompt
        assert "System Resilience Patterns" in prompt
        assert "Buddhist philosophy" in prompt
        assert "Technical leadership" in prompt
        assert "BRIDGE_CONCEPT:" in prompt
        assert "REASONING:" in prompt
        assert "CONFIDENCE:" in prompt
        assert "NO_CONNECTION" in prompt

    def test_parses_valid_connection_response(self, agent, sample_dormant_notes, sample_permanent_notes):
        source = sample_dormant_notes[0]
        target = sample_permanent_notes[0]
        
        claude_response = """BRIDGE_CONCEPT: Both address designing for uncertainty and change
REASONING: Buddhist impermanence teaches that change is constant and we must adapt, while system resilience patterns help distributed systems handle uncertainty and failures gracefully.
ACTION: Consider how Buddhist acceptance of change could inform incident response planning and system design philosophy.
CONFIDENCE: 0.8"""
        
        connection = agent._parse_connection_response(claude_response, source, target)
        
        assert connection is not None
        assert connection.source_note_title == "Triangle of emptiness"
        assert connection.target_note_title == "System Resilience Patterns"
        assert "uncertainty and change" in connection.bridge_concept
        assert connection.confidence_score == 0.8
        assert "incident response" in connection.suggested_action

    def test_parses_no_connection_response(self, agent, sample_dormant_notes, sample_permanent_notes):
        source = sample_dormant_notes[0]
        target = sample_permanent_notes[0]
        
        claude_response = "NO_CONNECTION"
        
        connection = agent._parse_connection_response(claude_response, source, target)
        
        assert connection is None

    def test_filters_low_confidence_connections(self, agent, sample_dormant_notes, sample_permanent_notes):
        # Mock connections with different confidence scores
        high_confidence = ConnectionSuggestion(
            source_note_title="Note 1",
            target_note_title="Note 2", 
            bridge_concept="Strong bridge",
            reasoning="Good reasoning",
            suggested_action="Clear action",
            confidence_score=0.8,
            priority_rank=0,
            discovered_at=datetime.now()
        )
        
        low_confidence = ConnectionSuggestion(
            source_note_title="Note 3",
            target_note_title="Note 4",
            bridge_concept="Weak bridge", 
            reasoning="Poor reasoning",
            suggested_action="Vague action",
            confidence_score=0.4,  # Below threshold of 0.6
            priority_rank=0,
            discovered_at=datetime.now()
        )
        
        with patch.object(agent, '_find_connections_for_note', new_callable=AsyncMock) as mock_find:
            # Return both connections for the first call, empty for second
            mock_find.side_effect = [[high_confidence, low_confidence], []]
            
            async def test_run():
                results = await agent.discover_connections(
                    sample_dormant_notes, 
                    sample_permanent_notes
                )
                
                # Should only return high-confidence connection
                assert len(results) == 1
                assert results[0].confidence_score == 0.8
                assert results[0].priority_rank == 1  # Assigned during ranking
            
            asyncio.run(test_run())

    def test_prioritizes_connections_by_confidence(self, agent, sample_dormant_notes, sample_permanent_notes):
        # Mock connections with different confidence scores
        medium_confidence = ConnectionSuggestion(
            source_note_title="Note 1",
            target_note_title="Note 2",
            bridge_concept="Medium bridge", 
            reasoning="OK reasoning",
            suggested_action="OK action",
            confidence_score=0.7,
            priority_rank=0,
            discovered_at=datetime.now()
        )
        
        high_confidence = ConnectionSuggestion(
            source_note_title="Note 3", 
            target_note_title="Note 4",
            bridge_concept="Strong bridge",
            reasoning="Excellent reasoning", 
            suggested_action="Clear action",
            confidence_score=0.9,
            priority_rank=0,
            discovered_at=datetime.now()
        )
        
        with patch.object(agent, '_find_connections_for_note', new_callable=AsyncMock) as mock_find:
            # Return both connections for the first call, empty for second
            mock_find.side_effect = [[medium_confidence, high_confidence], []]
            
            async def test_run():
                results = await agent.discover_connections(
                    sample_dormant_notes,
                    sample_permanent_notes
                )
                
                # Should return both, but high confidence first
                assert len(results) == 2
                assert results[0].confidence_score == 0.9
                assert results[0].priority_rank == 1
                assert results[1].confidence_score == 0.7
                assert results[1].priority_rank == 2
            
            asyncio.run(test_run())


@pytest.mark.integration
class TestConnectionAgentIntegration:
    """Integration tests that require actual Claude API key (run separately)."""
    
    @pytest.mark.skip(reason="Requires actual Claude API key")
    async def test_real_connection_discovery(self):
        # This test would require a real API key and would make actual Claude API calls
        # Skip by default to avoid API costs during regular testing
        agent = ConnectionAgent(api_key="real-api-key-here")
        
        buddhist_note = DomainNote(
            title="Impermanence meditation",
            content="Everything arises and passes away. This is the fundamental nature of reality according to Buddhist teaching.",
            domain="Buddhist philosophy",
            age_days=100
        )
        
        tech_note = DomainNote(
            title="Microservice resilience", 
            content="Services must be designed to handle failures gracefully. Circuit breakers help prevent cascade failures.",
            domain="Technical leadership",
            age_days=50
        )
        
        connections = await agent.discover_connections([buddhist_note], [tech_note])
        
        # Would verify that Claude finds meaningful connections
        assert len(connections) > 0
        assert connections[0].confidence_score > 0.6