# v0.2.16
# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
from genlayer import *
import json

class Contract(gl.Contract):
    # Counters & Admin Settings
    total_deals: u256
    platform_fee_bps: u256          # default 500 = 5%
    owner: Address
    
    # Deal data (serialized as JSON strings to keep types simple and compliant with Rule 4/5)
    deals: TreeMap[u256, str]       # deal_id → JSON {brand, influencer, amount, brief, post_url, deadline_ts, retention_check_ts, verification_result}
    deal_status: TreeMap[u256, str] # deal_id → "OPEN"|"SUBMITTED"|"PAID"|"REJECTED"|"CLAWED_BACK"
    deal_escrow: TreeMap[u256, u256]  # deal_id → locked amount (in cents)
    
    # Reputation basis points (0 - 10000, where 10000 represents 100.00% or perfect rating)
    influencer_score: TreeMap[Address, u256]
    brand_score: TreeMap[Address, u256]

    def __init__(self):
        self.total_deals = u256(0)
        self.platform_fee_bps = u256(500)  # 5% default
        self.owner = gl.message.sender_address

    @gl.public.write
    def set_platform_fee(self, fee_bps: int):
        assert gl.message.sender_address == self.owner, "Only the owner can update the platform fee"
        assert fee_bps <= 1000, "Platform fee cannot exceed 10%"
        self.platform_fee_bps = u256(fee_bps)

    @gl.public.write
    def create_deal(self, influencer: Address, amount_cents: int, brief_json: str, deadline_days: int) -> u256:
        # Check inputs
        assert amount_cents > 0, "Escrow amount must be positive"
        assert deadline_days > 0, "Deadline must be in the future"
        
        deal_id = self.total_deals
        self.total_deals = self.total_deals + u256(1)
        
        # Calculate deadline using block_timestamp in seconds
        deadline_ts = gl.block_timestamp() + u256(deadline_days * 86400)
        
        # Construct deal JSON dictionary
        deal_data = {
            "id": int(deal_id),
            "brand": str(gl.message.sender_address),
            "influencer": str(influencer),
            "amount": int(amount_cents),
            "brief": brief_json,
            "post_url": "",
            "deadline_ts": int(deadline_ts),
            "retention_check_ts": 0
        }
        
        self.deals[deal_id] = json.dumps(deal_data)
        self.deal_status[deal_id] = "OPEN"
        self.deal_escrow[deal_id] = u256(amount_cents)
        
        return deal_id

    @gl.public.write
    def submit_post(self, deal_id: u256, post_url: str):
        # Verify deal exists and is open
        status = self.deal_status[deal_id]
        assert status == "OPEN", "Deal is not in OPEN status"
        
        deal_str = self.deals[deal_id]
        assert len(deal_str) > 0, "Deal does not exist"
        
        deal_data = json.loads(deal_str)
        
        # Verify caller is the designated influencer
        caller_str = str(gl.message.sender_address)
        assert deal_data["influencer"].lower() == caller_str.lower(), "Only the assigned influencer can submit a post"
        
        # Check deadline
        current_ts = gl.block_timestamp()
        assert u256(current_ts) <= u256(deal_data["deadline_ts"]), "Submission deadline has passed"
        assert len(post_url) > 0, "Post URL cannot be empty"
        
        # Update post details and set status to SUBMITTED
        deal_data["post_url"] = post_url
        self.deals[deal_id] = json.dumps(deal_data)
        self.deal_status[deal_id] = "SUBMITTED"

    @gl.public.write
    def verify_and_settle(self, deal_id: u256):
        # Fetch and verify status
        status = self.deal_status[deal_id]
        assert status == "SUBMITTED", "Deal has not been submitted or is already settled"
        
        deal_str = self.deals[deal_id]
        deal_data = json.loads(deal_str)
        
        post_url = deal_data["post_url"]
        brief_json = deal_data["brief"]
        influencer = Address(deal_data["influencer"])
        brand = Address(deal_data["brand"])
        
        # Wrap AI and web calls inside run_nondet_unsafe
        def leader_fn():
            # Scrape content from post URL
            page = gl.nondet.web.render(post_url, mode="text")
            
            prompt = f"""
You are an impartial brand-compliance auditor. Given:
- BRIEF: {brief_json}
- POST CONTENT (scraped): {page}

Evaluate strictly:
1. Does the post mention the required product/brand name the required number of times?
2. Is the tone aligned with the brief (positive/neutral/playful)?
3. Are required hashtags/links present?
4. Does the content length meet the minimum?
5. Any red flags (bot-like engagement, fake views, off-brand content)?

Return STRICT JSON:
{{
  "compliance_score": 0-100,
  "tone_match": true|false,
  "required_elements_present": true|false,
  "red_flags": [],
  "should_pay": true|false,
  "bonus_eligible": true|false,
  "reasoning": "<2-sentence explanation>"
}}
"""
            res = gl.nondet.exec_prompt(prompt, response_format="json")
            return json.dumps(res)

        def validator_fn(leader_result) -> bool:
            if not isinstance(leader_result, gl.vm.Return):
                return False
            try:
                val = json.loads(leader_result.calldata)
                required_keys = [
                    "compliance_score", "tone_match", "required_elements_present",
                    "red_flags", "should_pay", "bonus_eligible", "reasoning"
                ]
                for key in required_keys:
                    if key not in val:
                        return False
                return True
            except:
                return False

        # Run non-deterministic consensus execution
        result_str = gl.vm.run_nondet_unsafe(leader_fn, validator_fn)
        res = json.loads(result_str)
        
        compliance_score = int(res["compliance_score"])
        tone_match = bool(res["tone_match"])
        required_elements_present = bool(res["required_elements_present"])
        red_flags = list(res["red_flags"])
        should_pay = bool(res["should_pay"])
        bonus_eligible = bool(res["bonus_eligible"])
        reasoning = str(res["reasoning"])
        
        # Enforce contract-level compliance check logic:
        # should_pay = true ONLY IF compliance_score >= 75 AND tone_match AND required_elements_present AND red_flags is empty
        calculated_should_pay = (compliance_score >= 75) and tone_match and required_elements_present and (len(red_flags) == 0)
        final_should_pay = should_pay and calculated_should_pay
        
        if final_should_pay:
            self.deal_status[deal_id] = "PAID"
            self.deal_escrow[deal_id] = u256(0)
            
            # Update scores (boost influencer +200 bps, brand +100 bps)
            current_inf = self.get_influencer_score(influencer)
            new_inf = current_inf + u256(200)
            self.influencer_score[influencer] = u256(10000) if new_inf > u256(10000) else new_inf
            
            current_brand = self.get_brand_score(brand)
            new_brand = current_brand + u256(100)
            self.brand_score[brand] = u256(10000) if new_brand > u256(10000) else new_brand
            
            # Setup retention check timestamp for 30 days from now
            deal_data["retention_check_ts"] = int(gl.block_timestamp() + u256(30 * 86400))
        else:
            self.deal_status[deal_id] = "REJECTED"
            self.deal_escrow[deal_id] = u256(0)
            
            # Penalize influencer reputation (-500 bps)
            current_inf = self.get_influencer_score(influencer)
            new_inf = current_inf - u256(500) if current_inf >= u256(500) else u256(0)
            self.influencer_score[influencer] = new_inf
            
        # Store detailed evaluation output
        deal_data["verification_result"] = {
            "compliance_score": compliance_score,
            "tone_match": tone_match,
            "required_elements_present": required_elements_present,
            "red_flags": red_flags,
            "should_pay": final_should_pay,
            "bonus_eligible": bonus_eligible,
            "reasoning": reasoning
        }
        self.deals[deal_id] = json.dumps(deal_data)

    @gl.public.write
    def retention_check(self, deal_id: u256):
        status = self.deal_status[deal_id]
        assert status == "PAID", "Retention check can only be run on PAID campaigns"
        
        deal_str = self.deals[deal_id]
        deal_data = json.loads(deal_str)
        
        retention_check_ts = deal_data.get("retention_check_ts", 0)
        assert retention_check_ts > 0, "Retention period is not scheduled"
        
        current_ts = gl.block_timestamp()
        assert u256(current_ts) >= u256(retention_check_ts), "Retention period (30 days) has not expired yet"
        
        post_url = deal_data["post_url"]
        influencer = Address(deal_data["influencer"])
        
        def leader_fn():
            try:
                page = gl.nondet.web.render(post_url, mode="text")
                prompt = f"""
Analyze this web scrape content. Is the original post at '{post_url}' missing, deleted, or unavailable?
CONTENT: {page}

Return STRICT JSON:
{{
  "deleted": true|false,
  "reason": "<short summary>"
}}
"""
                res = gl.nondet.exec_prompt(prompt, response_format="json")
                return json.dumps(res)
            except:
                return json.dumps({"deleted": True, "reason": "HTTP or render error"})

        def validator_fn(leader_result) -> bool:
            if not isinstance(leader_result, gl.vm.Return):
                return False
            try:
                val = json.loads(leader_result.calldata)
                return "deleted" in val
            except:
                return False

        # Run non-deterministic consensus
        result_str = gl.vm.run_nondet_unsafe(leader_fn, validator_fn)
        res = json.loads(result_str)
        deleted = bool(res["deleted"])
        
        if deleted:
            # Post was deleted! Claw back 20% penalty
            amount_cents = int(deal_data["amount"])
            penalty_cents = amount_cents * 20 // 100
            
            self.deal_status[deal_id] = "CLAWED_BACK"
            deal_data["clawback_amount"] = penalty_cents
            deal_data["retention_status"] = "DELETED"
            
            # Heavy reputation hit for post deletion (-2000 bps)
            current_inf = self.get_influencer_score(influencer)
            new_inf = current_inf - u256(2000) if current_inf >= u256(2000) else u256(0)
            self.influencer_score[influencer] = new_inf
        else:
            deal_data["retention_status"] = "VERIFIED"
            
        self.deals[deal_id] = json.dumps(deal_data)

    @gl.public.view
    def get_deal(self, deal_id: u256) -> str:
        return self.deals[deal_id]

    @gl.public.view
    def get_influencer_score(self, addr: Address) -> u256:
        score = self.influencer_score[addr]
        # Set default reputation to 10000 (100.00%) for first-time influencers
        if score == u256(0):
            return u256(10000)
        return score

    @gl.public.view
    def get_brand_score(self, addr: Address) -> u256:
        score = self.brand_score[addr]
        # Set default reputation to 10000 (100.00%) for first-time brands
        if score == u256(0):
            return u256(10000)
        return score
