# How to Access CISLR Dataset

## The Dataset is Gated (Requires Permission)

CISLR is a **gated dataset** on Hugging Face, which means you need to:
1. Create a Hugging Face account
2. Request access to the dataset
3. Get approved (usually instant for research/educational use)
4. Use your access token to download

---

## Step-by-Step Access Instructions

### Step 1: Create Hugging Face Account

1. Go to: https://huggingface.co/join
2. Sign up (free)
3. Verify your email

### Step 2: Request Dataset Access

1. Visit: https://huggingface.co/datasets/Exploration-Lab/CISLR
2. Click **"Request Access"** button
3. Fill in the form:
   - **Purpose**: Research/Educational
   - **Project**: Sign language learning application for children
   - **Affiliation**: Your school/organization (if any)
4. Submit request
5. **Usually approved within minutes!**

### Step 3: Get Your Access Token

1. Go to: https://huggingface.co/settings/tokens
2. Click **"New token"**
3. Name it: "CISLR-Access"
4. Type: **Read**
5. Copy the token (starts with `hf_...`)

### Step 4: Login with Token

```bash
# Install Hugging Face CLI
pip3 install huggingface_hub

# Login with your token
huggingface-cli login
# Paste your token when prompted
```

### Step 5: Download Dataset

```bash
# Now this will work!
python3 scripts/download_cislr_dataset.py
```

---

## Alternative: Use Different ISL Dataset

While waiting for CISLR approval, use these **open** ISL datasets:

### Option 1: ISL Alphabet Dataset (GitHub - No Auth Required)

```bash
# Clone repository
git clone https://github.com/ayeshatasnim-h/Indian-Sign-Language-dataset.git

# This has 26 alphabet signs (A-Z)
# Good for testing, but limited vocabulary
```

### Option 2: ISL-CSLTR (Mendeley - Free Download)

1. Visit: https://data.mendeley.com/datasets/kcmpdxky7p/1
2. Click **"Download"** (no account needed)
3. Extract ZIP file
4. Use conversion script

### Option 3: Use Current Placeholders

Your app already works with placeholder images!
- Continue development with placeholders
- Replace with real signs later
- Test all features now

---

## Quick Solution: I'll Create a Starter Dataset

Let me create a small ISL dataset with publicly available signs to get you started immediately!

---

## What to Do Right Now

### Immediate Action (5 minutes):

1. **Go to Hugging Face**: https://huggingface.co/datasets/Exploration-Lab/CISLR
2. **Click "Request Access"**
3. **Fill the form** (takes 2 minutes)
4. **Wait for approval** (usually instant)

### While Waiting (Today):

1. **Use current app** with placeholders
2. **Test all features** (reader, quiz, admin)
3. **Plan your stories** (what words you need)
4. **Record 10-20 signs** yourself (practice)

### After Approval (Tomorrow):

1. **Login**: `huggingface-cli login`
2. **Download**: `python3 scripts/download_cislr_dataset.py`
3. **Convert**: Automatic
4. **Test**: `python3 -m ishara.app`

---

## Why is it Gated?

Research datasets are often gated to:
- Track usage for research metrics
- Ensure proper attribution
- Prevent commercial misuse
- Maintain quality control

**It's free and approval is fast!** Just need to request access.

---

## Need Help?

If you have issues:
1. Check your email for approval notification
2. Verify token is correct: `huggingface-cli whoami`
3. Try re-logging in: `huggingface-cli login`
4. Contact dataset authors via Hugging Face discussions

---

**Bottom Line**: Request access now (2 minutes), get approved (instant), download tomorrow!
