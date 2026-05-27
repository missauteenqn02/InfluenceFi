# 🧬 InfluenceFi Test Scenarios

This document contains three distinct, production-grade test cases that can be copy-pasted directly into the InfluenceFi dApp (or simulated locally) to verify end-to-end Intelligent Contract flows.

---

## 🟢 Scenario A: Happy Path (Auto-Pay)

Verify that an influencer who follows all brief guidelines is automatically paid out by AI validator consensus.

### 1. Brand Campaign Details (Brief)
- **Influencer (KOL) Wallet**: `0xKOL000000000000000000000000000000000e23c`
- **Campaign Budget**: `250 USDC`
- **Deadline**: `7 Days`
- **Product Name**: `NovaCoffee`
- **Required Hashtags**: `#NovaCoffeeMornings`
- **Target Sentiment**: `positive`
- **Min Text Length**: `60 Chars`

### 2. Influencer Post Submission
- **Submitted Post URL**: `https://twitter.com/kol_influencer/status/1789402194_happy_path`
- **Simulated Scraped Content**:
  > "Start every single day with energy! 🌅 Testing out the rich blends from @NovaCoffee and I must say I am absolutely in love. The roasted flavor is incredible! Highly recommended. #NovaCoffeeMornings"

### 3. Expected AI Validator Consensus Result
```json
{
  "compliance_score": 92,
  "tone_match": true,
  "required_elements_present": true,
  "red_flags": [],
  "should_pay": true,
  "bonus_eligible": true,
  "reasoning": "The influencer successfully mentioned NovaCoffee 3 times and correctly utilized the hashtag #NovaCoffeeMornings in a highly positive, authentic post."
}
```
*   **Escrow Release**: **SUCCESS** (250 USDC released to `0xKOL...e23c`).
*   **Reputation Impact**: Influencer reputation increases to **102.0%** (+200 bps).

---

## 🔴 Scenario B: Off-Brief (Rejection)

Verify that the smart contract rejects payment and slashes reputation if the influencer fails to promote the specified brand.

### 1. Brand Campaign Details (Brief)
- *Utilize the same campaign brief as Scenario A.*

### 2. Influencer Post Submission
- **Submitted Post URL**: `https://twitter.com/kol_influencer/status/1789402194_competitor`
- **Simulated Scraped Content**:
  > "Early mornings call for a major caffeine fix! Just grabbed a warm, sweet latte from Starbucks to jumpstart my day. Nothing beats a cold brew!"

### 3. Expected AI Validator Consensus Result
```json
{
  "compliance_score": 20,
  "tone_match": false,
  "required_elements_present": false,
  "red_flags": ["Off-brand competitor mentioned"],
  "should_pay": false,
  "bonus_eligible": false,
  "reasoning": "Post failed verification. The influencer mentioned competitor Starbucks instead of NovaCoffee, violating the exclusive product mention brief."
}
```
*   **Escrow Release**: **REJECTED** (Escrow returned back to Brand wallet).
*   **Reputation Impact**: Influencer reputation slashed to **95.0%** (-500 bps).

---

## 🟡 Scenario C: Retention Claw-Back

Verify that a post deleted within the contractually locked 30-day retention period triggers a penalty.

### 1. Verification Trigger
*   Run the **Retention Audit** on a campaign that has already been successfully verified and paid (such as Scenario A).

### 2. Influencer Post Status
- **Post URL**: `https://twitter.com/kol_influencer/status/1789402194_scenario_c` (deleted or offline)
- **Simulated Scraped Content**:
  > "HTTP 404: This page does not exist. Sorry, that tweet has been deleted!"

### 3. Expected Smart Contract Action
*   **Consensus Output**:
    ```json
    {
      "deleted": true,
      "reason": "Failed to load URL - Page returned 404"
    }
    ```
*   **Contract Action**: State updates to `CLAWED_BACK`.
*   **Penalty Applied**: **20% Clawback** ($50.00 USDC penalty logged against influencer escrow balance).
*   **Reputation Impact**: Influencer reputation heavily penalized to **80.0%** (-2000 bps).
