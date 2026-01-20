# X Algorithm Complete Reference Guide

> This document contains the complete algorithm knowledge extracted from the open-sourced X recommendation system. Use this as context for post analysis and scoring.

## Table of Contents

1. [System Architecture](#system-architecture)
2. [The 18 Engagement Signals](#the-18-engagement-signals)
3. [Scoring Formula](#scoring-formula)
4. [Ranking Pipeline](#ranking-pipeline)
5. [Content Filtering](#content-filtering)
6. [Optimization Strategies](#optimization-strategies)
7. [Red Flags & Penalties](#red-flags--penalties)

---

## System Architecture

The X recommendation system consists of four main components:

### 1. Home Mixer (Orchestration)
- Assembles the For You feed
- Runs the candidate pipeline stages
- Applies all filters and scorers

### 2. Phoenix (ML Ranking)
Two functions:
- **Retrieval**: Two-tower model finds relevant out-of-network posts
- **Ranking**: Grok-based transformer predicts engagement probabilities

### 3. Thunder (In-Network Storage)
- Stores recent posts from all users
- Serves posts from accounts you follow
- Sub-millisecond lookups

### 4. Candidate Pipeline
- Reusable framework for filtering and ranking
- Parallel execution where possible
- Graceful error handling

---

## The 18 Engagement Signals

The Phoenix transformer model predicts probabilities for 18 distinct user actions:

### Positive Signals (Boost Ranking)

| Signal | Description | Impact |
|--------|-------------|--------|
| `P(favorite)` | Likelihood user will like the post | **HIGHEST** - Primary ranking signal |
| `P(reply)` | Likelihood user will reply | **HIGH** - Drives conversation |
| `P(repost)` | Likelihood user will repost | **HIGH** - Amplification signal |
| `P(quote)` | Likelihood user will quote tweet | **MEDIUM-HIGH** - Engagement with context |
| `P(click)` | Likelihood user will click | **MEDIUM** - Content interest |
| `P(profile_click)` | Likelihood user visits author profile | **MEDIUM** - Author interest |
| `P(video_view)` | Video quality view probability | **MEDIUM** - Only if video present |
| `P(photo_expand)` | Photo expansion probability | **MEDIUM** - Visual engagement |
| `P(share)` | General share action | **MEDIUM** |
| `P(share_dm)` | Share via direct message | **MEDIUM** - High value share |
| `P(share_copy_link)` | Share via copy link | **MEDIUM** |
| `P(dwell)` | Time spent viewing post | **MEDIUM** - Content quality signal |
| `P(follow_author)` | Likelihood to follow author | **MEDIUM** - Discovery signal |
| `dwell_time` | Raw dwell time in milliseconds | **MEDIUM** - Continuous signal |

### Negative Signals (Hurt Ranking)

| Signal | Description | Impact |
|--------|-------------|--------|
| `P(not_interested)` | User marks as not interested | **PENALTY** - Reduces reach |
| `P(block_author)` | User blocks the author | **SEVERE PENALTY** |
| `P(mute_author)` | User mutes the author | **HEAVY PENALTY** |
| `P(report)` | User reports the post | **SEVERE PENALTY** |

---

## Scoring Formula

### Basic Formula

```
Final Score = Σ(weight_i × P(action_i)) + offset
```

### Weighted Combination

```
combined_score =
    (FAVORITE_WEIGHT × P(favorite))
  + (REPLY_WEIGHT × P(reply))
  + (RETWEET_WEIGHT × P(repost))
  + (QUOTE_WEIGHT × P(quote))
  + (CLICK_WEIGHT × P(click))
  + (PROFILE_CLICK_WEIGHT × P(profile_click))
  + (VQV_WEIGHT × P(video_view))      [only if video > MIN_DURATION]
  + (PHOTO_EXPAND_WEIGHT × P(photo_expand))
  + (SHARE_WEIGHT × P(share))
  + (SHARE_DM_WEIGHT × P(share_dm))
  + (SHARE_COPY_LINK_WEIGHT × P(share_copy_link))
  + (DWELL_WEIGHT × P(dwell))
  + (DWELL_TIME_WEIGHT × dwell_time_ms)
  + (FOLLOW_AUTHOR_WEIGHT × P(follow_author))
  - (NOT_INTERESTED_WEIGHT × P(not_interested))
  - (BLOCK_AUTHOR_WEIGHT × P(block_author))
  - (MUTE_AUTHOR_WEIGHT × P(mute_author))
  - (REPORT_WEIGHT × P(report))
```

### Score Adjustments

1. **Author Diversity Penalty**:
   ```
   multiplier = (1 - floor) × decay^position + floor
   adjusted_score = weighted_score × multiplier
   ```
   - First post from author: full score
   - Subsequent posts: exponentially decayed

2. **Out-of-Network Reduction**:
   ```
   if post.in_network == false:
       final_score = base_score × OON_WEIGHT_FACTOR
   ```
   - In-network posts (from followed accounts) get full score
   - Out-of-network posts are attenuated

---

## Ranking Pipeline

### Pipeline Stages (in order)

1. **Query Hydration**
   - Fetch user's recent engagement history (last 32 interactions)
   - Load user preferences (muted keywords, blocked users)
   - Get following list

2. **Candidate Sourcing**
   - Thunder: Recent posts from followed accounts
   - Phoenix Retrieval: ML-discovered posts from global corpus

3. **Candidate Hydration**
   - Core post data (text, media)
   - Author information
   - Video duration
   - Subscription status

4. **Pre-Scoring Filters**
   - Remove duplicates
   - Remove old posts
   - Remove user's own posts
   - Remove blocked/muted authors
   - Remove muted keywords
   - Remove previously seen posts

5. **Scoring** (Sequential)
   - Phoenix Scorer → ML predictions
   - Weighted Scorer → Combined score
   - Author Diversity Scorer → Decay repeated authors
   - OON Scorer → Reduce out-of-network

6. **Selection**
   - Sort by final score (descending)
   - Select top K candidates

7. **Post-Selection Filters**
   - Visibility filtering (spam/violence/deleted)
   - Conversation deduplication

---

## Content Filtering

### Pre-Scoring Filters

| Filter | What It Removes |
|--------|-----------------|
| DropDuplicatesFilter | Exact duplicate post IDs |
| CoreDataHydrationFilter | Posts missing metadata |
| AgeFilter | Posts older than threshold |
| SelfTweetFilter | User's own posts |
| RetweetDeduplicationFilter | Duplicate reposts |
| IneligibleSubscriptionFilter | Paywalled content |
| PreviouslySeenPostsFilter | Already seen posts |
| PreviouslyServedPostsFilter | Recently served posts |
| MutedKeywordFilter | Posts with muted keywords |
| AuthorSocialgraphFilter | Blocked/muted authors |

### Post-Selection Filters

| Filter | What It Removes |
|--------|-----------------|
| VFFilter | Deleted, spam, violence, gore |
| DedupConversationFilter | Duplicate thread branches |

---

## Optimization Strategies

### High-Impact Tactics

1. **Maximize P(favorite)**
   - Clear, valuable content
   - Emotional resonance
   - Relatable statements
   - Strong visuals

2. **Drive P(reply)**
   - Ask questions
   - Request opinions
   - Create debate (carefully)
   - Leave room for discussion

3. **Boost P(repost)**
   - Shareable insights
   - Quotable statements
   - Useful information
   - Breaking news

4. **Increase P(dwell)**
   - Hook in first line
   - Visual content
   - Threads for depth
   - Readable formatting

### Content Best Practices

**Optimal Post Structure:**
- Strong hook in first sentence
- 71-280 characters for quick engagement
- One clear message or idea
- Call-to-action when appropriate

**Media Impact:**
- Images boost engagement significantly
- Videos with quality views score higher
- GIFs can increase interaction
- Polls drive participation

**Thread Strategy:**
- Threads perform well for depth
- First tweet must hook attention
- Each tweet should standalone
- Clear progression of value

**Hashtag Guidelines:**
- 1-2 relevant hashtags maximum
- Placed at end or naturally integrated
- Avoid hashtag spam (>3)

### Engagement Boosters

1. **Questions** → Drives replies
2. **Controversial takes** → Drives engagement (risky)
3. **Personal stories** → Drives favorites
4. **Useful tips** → Drives reposts
5. **Visual content** → Drives all signals

---

## Red Flags & Penalties

### Content That Triggers Negative Signals

| Red Flag | Risk | Mitigation |
|----------|------|------------|
| Excessive hashtags (>3) | P(not_interested) | Limit to 1-2 |
| External links without context | P(not_interested) | Add value proposition |
| Aggressive/inflammatory tone | P(block), P(mute) | Soften language |
| Spam patterns | P(report), P(block) | Authentic content |
| Clickbait without substance | P(not_interested) | Deliver on promise |
| Muted keyword patterns | Filtered entirely | Avoid common triggers |
| Excessive self-promotion | P(mute) | Balance with value |
| Duplicate content | Filtered | Original content |
| Engagement bait | P(not_interested) | Genuine CTAs |

### Algorithm Pitfalls

1. **Same author penalty** - Don't flood the feed
2. **Recency matters** - Old posts rank lower
3. **In-network preference** - Out-of-network needs stronger signals
4. **Safety filters** - Aggressive content may be filtered
5. **Engagement history** - Model learns from past interactions

---

## Scoring Estimation Guidelines

For AI agent analysis, use these heuristics:

### High Score Indicators (70-100)
- Clear value proposition
- Emotional hook
- Question or CTA
- Media attachment
- Timely/relevant topic
- Conversational tone

### Medium Score Indicators (40-69)
- Decent content but missing hook
- Text-only without strong value
- Generic observations
- Missing CTA
- Average formatting

### Low Score Indicators (0-39)
- Spam patterns
- Excessive self-promotion
- Link dumps
- Hashtag abuse
- Inflammatory content
- No clear value

### Negative Signal Triggers
- +0.1-0.2 P(not_interested) for mild issues
- +0.2-0.4 P(block/mute) for moderate issues
- +0.4+ P(report) for severe violations

---

## Quick Reference Card

### The Algorithm Equation
```
Score = Engagement_Boost - Negative_Penalty - Author_Diversity_Decay
```

### Top 5 Signals (by impact)
1. P(favorite) - Make them like it
2. P(reply) - Make them respond
3. P(repost) - Make them share
4. P(dwell) - Make them read
5. Avoid negatives - Don't make them block

### The Golden Rule
**Create content that provides value and invites engagement without triggering negative reactions.**
