# 📜 GenLayer Studio Deployment Guide

This guide details the exact step-by-step procedure required to deploy the **InfluenceFi** Intelligent Contracts to the GenLayer Studio environment at `https://studio.genlayer.com/run-debug`.

---

## 🚀 Pre-Deploy Verification Checklist

Before compiling or saving any contract file in the GenLayer Studio, double-check that every `.py` file conforms to these **7 Critical Rules**:

- [ ] **Line 1 & 2** are exactly the required version header:
  ```python
  # v0.2.16
  # { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
  from genlayer import *
  ```
- [ ] **`__init__` contains NO assignments** to `TreeMap()` or `DynArray()` (these are auto-initialized by the virtual machine).
- [ ] **No `float` data types** are declared in any public method signature (use cents or basis points integers instead).
- [ ] **Only allowed GenLayer public types** are utilized (`str`, `bool`, `bytes`, `int`, sized ints `u8`..`u256`, `Address`, `DynArray`, `TreeMap`).
- [ ] **No python `dict` or `list` types** are used in global contract storage (always use `TreeMap[K, V]` or `DynArray[T]`).
- [ ] **Main contract class is named exactly `Contract`** and inherits from `gl.Contract`.
- [ ] **All non-deterministic calls** (`gl.nondet.*`) are correctly wrapped inside a `gl.vm.run_nondet_unsafe` execution block.

---

## 🛠️ Step-by-Step Deployment Sequence

To avoid caching and VM state conflicts in the browser, always follow this deployment sequence:

### Step 1 — Prepare the Studio Environment
1. Navigate to **`https://studio.genlayer.com/run-debug`** in your browser.
2. Click the **Settings (gear icon)** at the bottom-left sidebar.
3. Click **Reset Storage** and then **Confirm**.
4. Trigger a **Hard Refresh** on your browser using `Cmd+Shift+R` (macOS) or `Ctrl+F5` (Windows).

### Step 2 — Deploy the Sanity Check Contract First
Deploying `storage_test.py` is the single best insurance policy against wasted debug time. It confirms the compiler, version header, and basic VM storage are functioning perfectly.

1. Create a new file in the Studio editor and name it `storage_test.py`.
2. Copy and paste the contents of [contracts/storage_test.py](file:///Users/peter/AI/InfluenceFi/contracts/storage_test.py).
3. Click **Compile** (verify that no syntax errors are thrown).
4. Click **Deploy**.
5. Look at the transaction sidebar:
   - Click the deployment transaction.
   - **CRITICAL**: Verify that the transaction `Result` field shows **`SUCCESS`** (do not just assume it is successful because it says `FINALIZED`).

### Step 3 — Deploy the InfluenceFi Contract
1. Create a new file in the Studio editor and name it `influence_fi.py`.
2. Copy and paste the contents of [contracts/influence_fi.py](file:///Users/peter/AI/InfluenceFi/contracts/influence_fi.py).
3. Click **Compile**.
4. Click **Deploy**.
5. Once again, select the transaction in the sidebar and confirm that the transaction `Result` field contains **`SUCCESS`**.

---

## 🔍 Troubleshooting Map

| Symptom / Error Message | Root Cause | Resolution |
| :--- | :--- | :--- |
| `Contract Queues not found`<br>`Contract IdlenessPhase not found`<br>`Contract RevealingPhase not found` | Missing or incorrect version headers on the first two lines of the script. | Ensure the first two lines are exactly:<br>`# v0.2.16`<br>`# { "Depends": "py-genlayer:..." }` |
| `AssertionError: Is right the same storage type? TreeMap <- TreeMap` | Reassigned `TreeMap()` or `DynArray()` in `__init__`. | Remove any storage instantiations from your `__init__` constructor. Initialize only simple values (e.g. `self.total_deals = u256(0)`). |
| `Schema compile error` | Utilizing unsupported types like `float`, standard `dict`, or `list` in public signatures or storage. | Remove all `float` declarations. Convert standard `dict`/`list` storage fields to `TreeMap` or `DynArray` and serialise custom objects as JSON strings. |
| Contract shows "Not deployed yet" in sidebar, but transaction is `FINALIZED` | The transaction finalized, but execution failed with a hidden error during `__init__`. | Click the transaction in the left sidebar history. Expand the log parameters and look for the specific traceback inside the `Result` field. |
| Code was working yesterday, but fails compile/deploy today | Studio nodes or local browser cache have desynchronized storage states. | Run **Settings -> Reset Storage** and trigger a hard page refresh (`Cmd+Shift+R`). |
