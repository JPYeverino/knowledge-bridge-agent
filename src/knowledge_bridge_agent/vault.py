from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Optional
from dataclasses import dataclass
import re


@dataclass
class Note:
    filename: str
    content: str
    created_date: datetime
    _tags: Optional[List[str]] = None
    
    @property
    def tags(self) -> List[str]:
        if self._tags is None:
            self._tags = self._parse_tags_from_content()
        return self._tags
    
    def _parse_tags_from_content(self) -> List[str]:
        tags = set()
        
        # Find hashtags like #permanent, #meeting, #ideas/subcategory
        hashtag_pattern = r'#([a-zA-Z0-9_/-]+)'
        hashtags = re.findall(hashtag_pattern, self.content)
        tags.update(hashtags)
        
        # Find YAML frontmatter tags
        frontmatter_match = re.match(r'^---\n(.*?)\n---', self.content, re.DOTALL)
        if frontmatter_match:
            frontmatter = frontmatter_match.group(1)
            # Look for tags: [tag1, tag2] or tags: tag1, tag2
            tag_line_match = re.search(r'tags:\s*\[([^\]]+)\]', frontmatter)
            if tag_line_match:
                yaml_tags = [tag.strip().strip('"\'') for tag in tag_line_match.group(1).split(',')]
                tags.update(yaml_tags)
            else:
                # Look for tags: tag1, tag2 format
                tag_line_match = re.search(r'tags:\s*([^\n]+)', frontmatter)
                if tag_line_match:
                    yaml_tags = [tag.strip().strip('"\'') for tag in tag_line_match.group(1).split(',')]
                    tags.update(yaml_tags)
        
        return list(tags)
    
    def has_tag(self, tag: str) -> bool:
        return tag in self.tags
    
    def age_in_days(self) -> int:
        return (datetime.now() - self.created_date).days


class Vault:
    def __init__(self):
        self.notes: List[Note] = []
    
    def add_notes(self, notes: List[Note]) -> None:
        self.notes.extend(notes)
    
    def find_dormant_unprocessed_notes(self, min_age_days: int = 30) -> List[Note]:
        dormant_notes = []
        
        for note in self.notes:
            # Skip notes with #permanent tag
            if note.has_tag("permanent"):
                continue
            
            # Only include notes older than min_age_days
            if note.age_in_days() >= min_age_days:
                dormant_notes.append(note)
        
        return dormant_notes