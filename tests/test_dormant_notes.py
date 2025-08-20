import pytest
from datetime import datetime, timedelta
from pathlib import Path
from src.knowledge_bridge_agent.vault import Vault, Note


def test_finds_dormant_unprocessed_notes():
    # Given: Vault with various tags but many non-permanent notes
    # When: Agent scans for old notes without #permanent tag
    # Then: Returns candidates for processing into permanent knowledge
    # Agent helps decide: promote to permanent, connect to existing, or archive
    
    # Setup test vault with sample notes
    vault = Vault()
    
    # Create old notes without #permanent tag (should be found)
    old_date = datetime.now() - timedelta(days=60)
    dormant_note1 = Note("meeting-notes.md", 
                         content="# Meeting Notes\n\nSome ideas discussed in today's standup. #meeting #retrospective\n\n- Need to follow up on deployment issues\n- Team velocity looking good", 
                         created_date=old_date)
    dormant_note2 = Note("random-thoughts.md", 
                         content="---\ntags: [ideas, brainstorm]\n---\n\n# Random Thoughts\n\nInteresting concept about knowledge management. Maybe this could be automated somehow?\n\n#productivity", 
                         created_date=old_date)
    
    # Create recent notes (should not be found)
    recent_date = datetime.now() - timedelta(days=5)
    recent_note = Note("new-idea.md", 
                       content="# New Idea\n\nFresh thinking about #ideas and #innovation. This just came to me today!", 
                       created_date=recent_date)
    
    # Create old note with #permanent tag (should not be found)
    permanent_note = Note("important-concept.md", 
                          content="# Important Concept\n\nThis is key knowledge that should be preserved. #permanent #concepts #knowledge-base\n\nCore principles:\n- Always validate assumptions\n- Document decisions", 
                          created_date=old_date)
    
    vault.add_notes([dormant_note1, dormant_note2, recent_note, permanent_note])
    
    # When: Scan for dormant notes
    dormant_notes = vault.find_dormant_unprocessed_notes(min_age_days=30)
    
    # Then: Should find only old notes without #permanent tag
    assert len(dormant_notes) == 2
    note_names = [note.filename for note in dormant_notes]
    assert "meeting-notes.md" in note_names
    assert "random-thoughts.md" in note_names
    assert "new-idea.md" not in note_names
    assert "important-concept.md" not in note_names