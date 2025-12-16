### Description of the Moderation Bot (Reddit → Telegram)

This bot is a powerful assistant designed specifically for subreddit moderation teams, making the review and approval process faster, more convenient, and mobile-friendly.

#### Core Functionality
The bot continuously monitors the subreddit's moderation queue (including the mod queue and unmoderated submissions) using the official Reddit Data API. As soon as a new post requires review — whether it's a submission awaiting approval (e.g., in a subreddit with prior approval mode) or a post flagged by reports — the bot instantly sends a notification to a private Telegram chat or group accessible only to moderators.

#### What Each Notification Includes
- Post title
- Author name (u/username or [deleted])
- Direct link to the post on Reddit
- Text preview (first 500 characters if it's a self-text post)
- Inline action buttons:
  - ✅ Approve — approve the post
  - ❌ Remove — remove the post
  - 🚫 Spam — remove and mark as spam

#### How Moderation Works via Telegram
Moderators receive real-time alerts on their phone or computer without needing to constantly refresh the Reddit mod queue. They can review the post details directly in the Telegram chat.

With a single tap on one of the buttons:
- The bot performs the selected action via the Reddit API (approve, remove, or remove as spam)
- The buttons disappear from the message
- A confirmation popup appears in Telegram
- All actions are logged for accountability

#### Key Benefits
- Instant notifications for new posts requiring moderation
- Full mobile moderation — handle everything from your phone anytime
- Easy discussion of borderline posts directly in the Telegram group
- Fully compliant with Reddit's current API policy (Responsible Builder Policy, 2025)
- Secure authentication using refresh tokens (no password storage)

#### Ideal For
Medium to large subreddits where multiple moderators collaborate and quick response times are essential (e.g., news, meme, niche interest, or strictly moderated communities).

The bot does not publish or mirror content publicly, does not export data outside the moderation workflow, and exists solely to support the internal work of the moderation team — making it fully aligned with Reddit's guidelines for approved third-party moderation tools.
