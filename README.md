# Knowledge Bridge Agent 🧠

AI-powered cross-domain knowledge discovery for Obsidian vaults. Automatically finds dormant notes and suggests meaningful connections between different knowledge domains.

## 🚀 Quick Start

### 1. Installation
```bash
git clone https://github.com/JPYeverino/knowledge-bridge-agent.git
cd knowledge-bridge-agent
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

### 2. API Key Setup

Get your Anthropic API key from [console.anthropic.com](https://console.anthropic.com/)

**Option A: Environment Variable (Recommended)**
```bash
export ANTHROPIC_API_KEY='your-api-key-here'
```

**Option B: .env File**
```bash
echo 'ANTHROPIC_API_KEY=your-api-key-here' > .env
```

### 3. Usage

**Setup Guide:**
```bash
knowledge-bridge-agent setup
```

**Find Dormant Notes:**
```bash
knowledge-bridge-agent discover-dormant --vault-path /path/to/your/obsidian/vault
```

**Discover Cross-Domain Connections:**
```bash
knowledge-bridge-agent discover-connections --vault-path /path/to/your/obsidian/vault
```

## 🎯 Features

### Week 1: Dormant Note Discovery
- Finds notes older than 6 months without `#permanent` tag
- Parses Obsidian hashtags (`#tag`) and YAML frontmatter
- Identifies candidates for knowledge processing

### Week 2: Cross-Domain Connection Discovery  
- AI-powered semantic analysis (not keyword matching)
- Discovers meaningful bridges between different knowledge domains
- Autonomous prioritization with confidence scoring
- Actionable suggestions for knowledge synthesis

## 🔧 Development

**Run Tests:**
```bash
pytest tests/ -v
```

**Project Structure:**
```
src/knowledge_bridge_agent/
├── vault.py          # Note storage and dormant discovery
├── connections.py    # Cross-domain analysis with Claude API
└── main.py          # CLI interface

tests/
├── test_dormant_notes.py     # Week 1 functionality
├── test_connections.py       # Week 2 core logic
├── test_obsidian_tags.py     # Tag parsing
└── test_week2_integration.py # End-to-end validation
```

## 📋 Example Output

```
CONNECTION SUGGESTION:
Source: "meditation-on-change.md" (Buddhist philosophy)
Target: "system-resilience-patterns.md" (Technical leadership)
Bridge: Both address designing for uncertainty and impermanence
Action: Consider how Buddhist acceptance of change could inform incident response
Confidence: 0.8/1.0
```

## 🛠️ Architecture

- **Domain Modeling**: `Note`, `Vault`, `ConnectionAgent` classes
- **Async AI Integration**: Claude API with structured prompts
- **Test-Driven Development**: 17 tests with 94% coverage
- **Secure Configuration**: Environment variable API key management

## 🔄 Roadmap

- **Week 3**: Temporal reasoning and adaptive scheduling
- **Week 4**: Learning from user feedback and refinement
- **Future**: Real-time vault monitoring, batch processing

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with [Claude Code](https://claude.ai/code)
- Specification-Driven Development approach
- Inspired by the need for better personal knowledge management