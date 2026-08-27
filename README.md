# Discord Bot in VC 24/7

> **Note:** This bot is only used to stay in a Voice Channel 24/7. **THIS IS NOT A MUSIC BOT.** It sits in the channel to track and see how many hours you can accumulate in a Voice Channel.

A lightweight Python-based Discord bot designed to stay connected to a designated Voice Channel 24/7, automatically reconnecting if disconnected or moved, while sending real-time status updates and user activity logs to a cross-server text channel.

---

## ⚠️ Important Security Notice

Make sure to create a `.env` file in the root directory and include:
`BOT_TOKEN=PLACE_DISCORD_TOKEN_HERE`

---

## 🌟 Features

* **24/7 Voice Channel Presence:** Automatically stays in a designated Voice Channel (Server A) and auto-reconnects every 10 seconds if dropped.
* **Instant Disconnect & Move Protection:** Automatically rejoins the main Voice Channel if dragged away or kicked out by a user.
* **Cross-Server Logging:** Connects to a Voice Channel in one server while broadcasting status updates to a Text Channel in a completely different server (Server B).
* **Smart Reconnect Notifications:** Sends a startup notification on boot, with a 24-hour rate limit on reconnection messages to prevent spam during unstable network states.
* **User Activity Alerts:** Monitors and logs when server members disconnect from or move out of the target Voice Channel.
* **Audit Log Console Tracking:** Identifies and prints the exact user who moved or disconnected the bot directly to your terminal.

---

## 📋 Requirements

* Python 3.8 or higher
* Discord Bot Token with the following **Privileged Intents** enabled in the Developer Portal:
  * `Message Content Intent`
  * `Server Members Intent` (Optional, recommended)
* Discord Bot Permissions:
  * `View Channels`
  * `Connect`
  * `Speak`
  * `Send Messages`
  * `View Audit Log` (Required for tracking who moved/disconnected the bot)

---

## 🛠️ Installation & Setup

### 1. Clone the Repository
```bash
git clone [https://github.com/MrNoBody0402/discord-bot-in-VC-24-7.git](https://github.com/MrNoBody0402/discord-bot-in-VC-24-7.git)
cd discord-bot-in-VC-24-7
