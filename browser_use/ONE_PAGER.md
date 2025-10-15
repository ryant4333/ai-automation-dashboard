# AI-Powered Content Curation System - One Pager

**Type:** Proposal | **Date:** October 2025 | **Owner:** Ryan Taylor

## Executive Summary

An automated system to curate, summarize, and score AI/LLM/tech articles from multiple sources, learning from user feedback to surface the most relevant content. Track industry trends, emerging topics, and innovation velocity across the AI/tech landscape. Starting with Hugging Face Daily Papers, expandable to Substack and other sources.

## Problem (The Why)

**Current State:**
- Manually reviewing Hugging Face papers and tech articles is time-consuming
- Inconsistent review cadence - fall behind during busy periods
- No systematic way to track what's been reviewed or capture insights
- Miss interesting content buried in high-volume feeds

**Pain Points:**
- 30-60 minutes daily to manually scan articles
- No memory of past interests or patterns
- Information overload leads to abandoning the habit
- Valuable content gets lost
- No visibility into **industry trends** - which topics are heating up? What's getting traction?
- Miss the forest for the trees - hard to see macro patterns across individual articles

## Goal (The What)

Build an automated content curation system that:
1. **Filters** new articles from multiple sources daily
2. **Scores** relevance based on my interests (LLMs, AI, tech entrepreneurship)
3. **Summarizes** high-interest articles (score >3)
4. **Learns** from my feedback to improve scoring over time
5. **Tracks** review status and historical interest patterns
6. **Identifies trends** - which topics/technologies are appearing frequently
7. **Measures innovation velocity** - which areas are seeing rapid iteration

**Success Metrics:**
- Reduce daily review time from 30-60 min to <10 min
- Maintain daily review habit for 30+ consecutive days
- AI interest score accuracy >70% (compared to my manual review score)
- Zero missed high-value content
- Weekly trend report identifying top 5 emerging topics
- Monthly innovation velocity report showing accelerating vs. declining areas

## Proposed Solution (High-Level How)

**Architecture:**

```
                                                                    ┌─────────────┐
                                                                    │   n8n       │
                                                                    │ (scheduled) │
                                                                    └──────┬──────┘
                                                                           │
                                                                           ↓
RSS Feeds → Content Parser → Azure OpenAI (Scoring/Tagging/Summary) → FastAPI → SQLite DB → Markdown Digest
                                                                           ↑
                                                                           │
                                                                    ┌──────┴──────┐
                                                                    │  MCP Server │
                                                                    │ (AI access) │
                                                                    └─────────────┘
```

**Phase 1: MVP (Hugging Face Papers)**
1. **RSS Ingestion**: Fetch Hugging Face Daily Papers via RSS feed
2. **AI Processing**:
   - Score interest (0-5) based on title
   - Tag articles: [practical/theoretical, technical/overview, AI-related]
   - For score >3: Generate summary from abstract
3. **Storage**: SQLite database tracks:
   - All articles (URL, title, date, source)
   - AI interest score + tags
   - My review score (when added)
   - Review status (unread/reviewed)
4. **Output**: Daily markdown digest grouped by interest score

**Phase 2: API Layer**
- **FastAPI REST API** for n8n orchestration:
  - `GET /feeds` - List available RSS feeds
  - `GET /feeds/{feed_name}` - Fetch articles from specific feed
  - `GET /feeds/all` - Fetch from all configured feeds
  - `POST /articles/process` - Score, tag, and summarize articles
  - `GET /articles` - Query stored articles (with filters)
  - `POST /articles/{id}/review` - Submit manual review score
- **MCP Server** (optional) for AI agent access:
  - Tools for on-demand feed fetching
  - Interactive article analysis
  - Trend queries via Claude

**Phase 3: Expansion**
- Add Substack tech articles RSS
- Track "new since last run" vs. repeated content
- Feedback loop: Use my review scores to fine-tune prompts
- **Trend Analysis**: Extract topics/keywords, track frequency over time
- **Innovation Velocity**: Measure article volume and citation patterns by topic

**Phase 4: Advanced Integration**
- n8n workflows for automated processing
- Email/notification options
- Additional sources as needed
- Web dashboard for review interface

**Technology Stack:**
- Python 3.12
- RSS parsing library (feedparser)
- Azure OpenAI (GPT-4.1-mini for cost efficiency)
- SQLite for persistence
- FastAPI for REST API
- (Optional) MCP SDK for AI agent integration
- Markdown generation

**Why RSS over Browser Automation:**
- 10-20x cheaper (no browser overhead, fewer LLM calls)
- Faster execution (seconds vs. minutes)
- More reliable (no UI changes to break)
- Fallback to browser_use only if RSS unavailable

**Trend Tracking Features:**

1. **Topic Extraction**: AI extracts key topics/technologies from each article
   - Examples: "multimodal models", "agent frameworks", "RAG optimization"

2. **Frequency Analysis**: Track topic mentions over rolling time windows
   - Daily: What's hot today
   - Weekly: Emerging trends this week
   - Monthly: Long-term momentum

3. **Innovation Velocity Metrics**:
   - Article volume per topic (increasing = hot area)
   - New sub-topics appearing (rapid innovation)
   - Cross-topic connections (convergence patterns)

4. **Trend Reports**:
   - Weekly: "Topics gaining momentum"
   - Monthly: "Fast-moving vs. stable areas"
   - Quarterly: "Emerging opportunities for entrepreneurship"

## Alternatives Considered

| Approach | Pros | Cons | Decision |
|----------|------|------|----------|
| Browser automation only | Works on any site | Expensive, slow, fragile | Use only as fallback |
| Manual RSS reader | Free | No AI filtering, no learning | Doesn't solve core problem |
| Third-party curation services | Turnkey solution | Not personalized, ongoing cost | Need custom solution |
| Local LLM (Ollama) | No API costs | Slower, lower quality | Azure OpenAI better for work setup |

## Risks & Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| Azure OpenAI API costs | Medium | Use lightweight model (gpt-4.1-mini), score on titles first |
| RSS feeds change/break | High | Monitor feed health, fallback to browser automation |
| AI scoring doesn't match preferences | Medium | Collect feedback data, iterate on prompts |
| Database grows too large | Low | Implement archival strategy (>90 days) |
| Hugging Face changes feed format | Medium | Version feed parser, add tests |

## Implementation Plan

**Week 1: MVP**
- [ ] Set up RSS feed parsing for Hugging Face
- [ ] Design SQLite schema
- [ ] Build Azure OpenAI integration for scoring/tagging
- [ ] Generate first markdown digest

**Week 2: API Layer**
- [ ] Build FastAPI REST API wrapper
- [ ] Implement core endpoints (feeds, articles)
- [ ] Add database integration to API
- [ ] Test API with Postman/curl
- [ ] Create n8n workflow for daily fetch

**Week 3: Refinement & Integration**
- [ ] Add summary generation for high-interest articles
- [ ] Build feedback mechanism (manual review scoring via API)
- [ ] Deploy API (local or remote)
- [ ] Configure n8n scheduled workflow
- [ ] Add API authentication (if remote)

**Week 4: Expansion**
- [ ] Add Substack RSS feeds
- [ ] Implement "new content" detection
- [ ] Optimize prompts based on initial feedback
- [ ] Build topic extraction pipeline
- [ ] Create trend analysis queries

**Week 5: Trend Analytics**
- [ ] Implement frequency tracking
- [ ] Build innovation velocity calculations
- [ ] Generate weekly trend reports
- [ ] Add trend visualizations to digest

**Future:**
- MCP server for AI agent integration
- Additional sources (arXiv, Medium, etc.)
- Web dashboard for review interface
- Email/Slack notifications via n8n

## Open Questions

1. **Scheduling**: What time of day should the digest run? (Morning before work?)
2. **Historical articles**: Should we backfill past articles or start fresh?
3. **Notification**: Just check the markdown file daily, or want a notification?
4. **API Deployment**: Local-only or deploy to cloud (Railway, Render, VPS)?
5. **n8n Hosting**: Self-hosted locally or cloud-hosted instance?
6. **Authentication**: API keys, JWT, or local network trust?

## Appendix

**Example Markdown Digest Format:**
```markdown
# Daily AI Content Digest - 2025-10-15

## 🔥 Trending This Week
- **Multimodal Agents** (↑ 215%): 12 articles this week vs. 4 last week
- **Inference Optimization** (↑ 180%): Focus on latency reduction
- **AI Code Editors** (↑ 95%): Multiple new entrants, rapid iteration

## 📈 Innovation Velocity
- **Fast-moving**: Agent frameworks, prompt optimization
- **Heating up**: Computer use APIs, vision-language models
- **Stable**: Fine-tuning techniques, embeddings

## High Interest (Score 4-5) - 3 articles
- [Title] - [Source] - Score: 5
  Tags: practical, technical, AI
  Topics: multimodal-agents, computer-use
  Summary: ...

## Medium Interest (Score 3) - 5 articles
...

## Lower Interest (Score 1-2) - 12 articles
...
```

**Database Schema (Draft):**
```sql
articles (
  id, url, title, source, published_date,
  abstract, ai_interest_score, ai_tags,
  ai_summary, my_review_score, reviewed_status,
  created_at, updated_at
)

topics (
  id, topic_name, category, created_at
)

article_topics (
  id, article_id, topic_id, relevance_score
)

topic_trends (
  id, topic_id, date, article_count,
  velocity_score, trend_direction
)
```
