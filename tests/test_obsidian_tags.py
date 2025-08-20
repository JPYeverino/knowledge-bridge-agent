import pytest
from datetime import datetime
from src.knowledge_bridge_agent.vault import Note


def test_parses_hashtags_from_content():
    content = "# Meeting Notes\n\nDiscussed #productivity and #automation topics. #meeting/standup was useful."
    note = Note("test.md", content, datetime.now())
    
    assert "productivity" in note.tags
    assert "automation" in note.tags  
    assert "meeting/standup" in note.tags


def test_parses_yaml_frontmatter_tags():
    content = """---
tags: [permanent, concepts, knowledge-base]
created: 2024-01-01
---

# Important Concept

This note has YAML frontmatter tags."""
    
    note = Note("test.md", content, datetime.now())
    
    assert "permanent" in note.tags
    assert "concepts" in note.tags
    assert "knowledge-base" in note.tags


def test_parses_mixed_tag_formats():
    content = """---
tags: [frontmatter-tag, another]
---

# Mixed Tags

This note has both #hashtag and frontmatter tags. Also #nested/tag works."""
    
    note = Note("test.md", content, datetime.now())
    
    # Should find both types
    assert "frontmatter-tag" in note.tags
    assert "another" in note.tags
    assert "hashtag" in note.tags
    assert "nested/tag" in note.tags
    
    # Should have unique tags only
    assert len(note.tags) == 4


def test_no_tags_returns_empty_list():
    content = "# Simple Note\n\nJust some content with no tags at all."
    note = Note("test.md", content, datetime.now())
    
    assert note.tags == []