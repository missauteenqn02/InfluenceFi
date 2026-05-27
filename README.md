# 🚀 InfluenceFi — On-Chain Brand Deal Platform on GenLayer

**InfluenceFi** is a decentralized marketplace that bridges the gap between digital brands and content creators (KOLs) using AI-driven intelligent agreements. By utilizing GenLayer’s next-generation consensus framework, InfluenceFi automates social campaign verification and escrow payouts without relying on centralized, slow, or biased human arbitrators.

Traditional smart contracts on platforms like Ethereum cannot access the live web, parse raw text, or make subjective, brand-safe quality judgements. Through GenLayer’s non-deterministic web rendering and AI execution models, InfluenceFi evaluates posts for compliance (product mentions, correct hashtags, tone/sentiment), processes instant payments to creators, and continuously audits post retention—enforcing contract integrity directly on-chain.

> **✅ Deployed Contract Address:** `0x7F571871ab61b3eCFD984dA1C5acB3E0eF000493` (GenLayer Studio)

---

## 🏗️ Architecture Design Flow

```
+---------------+        1. Lock Escrow + Brief        +----------------------+
|  Brand Wallet | -----------------------------------> |                      |
+---------------+                                      |                      |
                                                       |  InfluenceFi Smart   |
+---------------+        2. Submit Social Post URL     |  Intelligent Contract|
|  Influencer   | -----------------------------------> |                      |
+---------------+                                      |                      |
                                                       +----------------------+
                                                                  |
                                                                  | 3. gl.vm.run_nondet_unsafe()
                                                                  v
                                                       +----------------------+
                                                       |  GenLayer Validator  |
                                                       |  Consensus Layer     |
                                                       +----------------------+
                                                              /        \
                                  3a. gl.nondet.web.render() /          \ 3b. gl.nondet.exec_prompt()
                                                            v            v
                                                     +------------+  +------------+
                                                     | Web Scrape |  |   AI LLM   |
                                                     | Social Post|  | Evaluator  |
                                                     +------------+  +------------+
                                                            \            /
                                                             v          v
                                                       +----------------------+
                                                       |  Impartial Report:   |
                                                       |  Compliance & Tone   |
                                                       +----------------------+
                                                                  |
       +----------------------------------------------------------+
       |
       +---> [IF PASSED] ---> 4a. Auto-payout to Influencer (escrow released)
       |
       +---> [IF FAILED] ---> 4b. Return escrow to Brand & penalize influencer
       |
       +---> [30 DAYS LATER] ---> 5. Retention check -> 20% clawback if deleted
```

---

## 📁 Repository Structure

```
InfluenceFi/
├── contracts/
│   ├── influence_fi.py          # Main Intelligent Contract (AI compliance + escrow)
│   └── storage_test.py          # Minimal sanity-check contract
├── frontend/
│   ├── index.html               # Single-page dApp UI
│   ├── app.js                   # Client-side GenLayer state & AI parser simulation
│   └── styles.css               # Modern, premium styling (Electric purple / glass)
├── scripts/
│   ├── deploy.md                # Step-by-step Studio deploy & troubleshooting guide
│   └── test_scenarios.md        # 3 copy-paste test scenarios (Happy Path, Rejection, Claw-back)
├── vercel.json                  # Vercel deployment config
├── README.md                    # Project overview and roadmap
└── .gitignore
```

---

## ⚠️ Lessons Learned — The 7 GenLayer Studio Rules

To succeed when deploying on GenLayer Studio (`https://studio.genlayer.com/run-debug`), all developers must adhere to these 7 battle-tested guidelines:

1.  **Mandatory Version Header**: The first two lines of every contract file must specify `# v0.2.16` and the py-genlayer dependency tag. Otherwise, execution context errors out.
2.  **No `TreeMap` / `DynArray` Reassignment**: Never initialize collections inside `__init__`. They are automatically instantiated by the virtual machine; assigning them manually throws a fatal `AssertionError`.
3.  **Strict Method Signatures**: Never use `float` types in public method signatures. Use standard or sized integers (e.g. cents for balance, basis points for rates).
4.  **Allowed Types Only**: Public signatures and returns must strictly use primitive types, sized integers, `Address`, or collections. Standard `dict` or `list` arrays are disallowed.
5.  **Clean Storage**: Any contract state variable must use `TreeMap[K, V]` or `DynArray[T]` rather than standard Python lists or dictionaries.
6.  **Class Naming Entry Point**: The main contract class must be named exactly `Contract` and extend `gl.Contract`.
7.  **Unsafe Block Wrap**: All external and non-deterministic operations (`gl.nondet.*`) must be encapsulated within `gl.vm.run_nondet_unsafe(leader_fn, validator_fn)`.

---

## 💻 Local Quickstart

The frontend is a lightweight, zero-dependency dApp built using vanilla web technologies. You can run it locally with any simple HTTP server:

1.  Open your terminal.
2.  Navigate to the project frontend directory:
    ```bash
    cd InfluenceFi/frontend
    ```
3.  Start a local development server:
    ```bash
    python3 -m http.server 8080
    ```
4.  Open your web browser and navigate to:
    ```
    http://localhost:8080
    ```

From the dashboard, you can swap between the Brand and Influencer wallets, create briefs, submit posts, and trigger the AI consensus engine to watch the funds and reputation scores update in real-time.

---

## 🔮 Future Roadmap

-   **Multi-Platform Scrapers**: Native API render engines for TikTok, YouTube Shorts, and Instagram Reels (measuring view counts and engagement).
-   **KOL Reputation NFTs**: On-chain, non-transferable reputation tokens issued to creators that dynamically display their rating score (basis points) in wallet aggregators.
-   **Fiat Escrow On-Ramp**: Stripe-to-USDC liquidity bridges allowing legacy brands to launch web3 brand campaigns using traditional credit cards.
-   **Automated Bonus Milestones**: Smart contracts that auto-distribute bonus payouts if a post exceeds target engagement rates (views/comments/likes) within 14 days of launch.
