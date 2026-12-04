# AWS S3 File Manager on EC2

A beginner AWS project: a small web app running on an **EC2** instance that lets you
**upload, list, download and delete** files stored in an **S3** bucket.

```
Browser ──► EC2 instance (Python Flask app, port 8000) ──► S3 bucket (private)
                   uses an IAM role: no access keys
```

**AWS services used:** EC2, S3, IAM (roles), VPC security groups
**Region:** `ap-southeast-2` (Sydney). Use it for every step.

---

## 勉強したこと

- Launching and connecting to a Linux server on EC2
- Storing files in S3 and keeping a bucket private
- Giving an EC2 instance permissions with an IAM role instead of access keys
- Least-privilege IAM policies
- Opening a port safely with a security group
- Running a Python web app as a background service with `systemd`

---

## Step 1: Create the S3 bucket

1. Open S3 → *Create bucket*.
2. Bucket name: something unique worldwide, e.g. `anna-file-manager-2026`.
   Write it down: it's your `BUCKET_NAME` from now on.
3. Leave　Block all public access turnedon. The app reaches the bucket through
   the IAM role, and downloads use short-lived signed links, so the bucket never has to be public.
4. Click *Create bucket*.

## Step 2: Create an IAM role for the instance

An IAM role is like a badge the instance wears. Code running on the instance gets
temporary credentials from it automatically, so you never store keys on the server.

1. Open **IAM** → *Roles* → *Create role*.
2. Trusted entity: **AWS service**, use case: **EC2** → *Next*.
3. Don't tick any policies → *Next*. Role name: `s3-file-manager-ec2-role` → *Create role*.
4. Open the new role → *Add permissions* → *Create inline policy* → *JSON*.
5. Paste [`iam/ec2-s3-policy.json`](iam/ec2-s3-policy.json) and replace both
   `BUCKET_NAME`s with your bucket name.
6. Policy name: `s3-file-manager-bucket-access` → *Create policy*.

This lets the instance list, read, upload and delete files in **that one bucket** only.

## Step 3: Attach the role to your instance

1. Open **EC2** → *Instances* and select your instance.
2. *Actions* → *Security* → *Modify IAM role*.
3. Choose `s3-file-manager-ec2-role` → *Update IAM role*.

## Step 4: Open the app's port in the security group

1. With the instance selected, open the *Security* tab and click the **security group** link.
2. *Edit inbound rules* → *Add rule*:
   - Type: **Custom TCP**, Port: **8000**
   - Source: **My IP** (only your computer can reach the app)
3. *Save rules*.

Keep the existing **SSH (port 22)** rule. EC2 Instance Connect uses it.

> If your IP address changes (different Wi-Fi, home vs. school), edit this rule and
> pick *My IP* again.

## Step 5: Put the code on GitHub

The instance downloads the code from GitHub, so push this folder to a new
**public** repository called `aws-s3-file-manager`. Check `git status` first:
no keys or `.pem` files should be listed.

## Step 6: Connect to the instance and install the app

1. Make sure the instance is **Running**, then select it → *Connect* →
   **EC2 Instance Connect** → *Connect*. A terminal opens in your browser.
2. Run these commands one block at a time (replace `YOUR_GITHUB_USERNAME`):

```bash
# Install git and pip
sudo dnf install -y git python3-pip

# Download the code
git clone https://github.com/YOUR_GITHUB_USERNAME/aws-s3-file-manager.git
cd aws-s3-file-manager

# Install the Python packages in a virtual environment
python3 -m venv venv
venv/bin/pip install -r requirements.txt
```

3. Quick test (replace `YOUR_BUCKET_NAME`):

```bash
venv/bin/python check_s3.py YOUR_BUCKET_NAME
```

   It should print `OK: ...`. If it says `AccessDenied` or `Unable to locate credentials`,
   go back to Steps 2–3.

## Step 7: Run it as a service

Running it as a service keeps the app going after you close the terminal, and starts
it again when the instance reboots.

```bash
bash deploy/install-service.sh YOUR_BUCKET_NAME
```

It should say `active (running)`. The script puts your bucket name into
[`deploy/filemanager.service`](deploy/filemanager.service), copies it into
`/etc/systemd/system/`, and starts it.

## Step 8: Use it

Find the instance's **Public IPv4 address** in the EC2 console and open:

```
http://PUBLIC_IP:8000
```

Upload a file, download it, delete it. You can also see the files appear in the
S3 console.

> The public IP changes every time you stop and start the instance. Check it again
> after a restart.

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Page doesn't load / times out | Instance not running, wrong IP, or port 8000 rule missing or set to an old IP (Step 4) |
| `Internal Server Error` | Run `sudo journalctl -u filemanager -n 50` to see the error |
| Service `failed` with `status=203/EXEC` | `gunicorn` isn't installed: run `venv/bin/pip install -r requirements.txt`, then `sudo systemctl restart filemanager` |
| `AccessDenied` in the logs | Role not attached (Step 3) or bucket name wrong in the policy (Step 2) |
| Instance Connect fails | The security group needs the SSH (port 22) rule |

After changing code on GitHub: `cd ~/aws-s3-file-manager && git pull && sudo systemctl restart filemanager`

## Cost

- **On the AWS Free plan:** usage comes out of your free credits; your card isn't charged.
- **EC2** is the part that uses credits/money: **stop the instance** when you're not using it
  (*Instance state* → *Stop instance*). Use a free-tier type such as `t3.micro`.
- **S3** costs almost nothing for a few small files.

## Security notes

- This app has **no login**. The security group (*My IP*) is the only thing keeping others
  out, so never set the port 8000 source to `0.0.0.0/0`.
- The app uses plain HTTP. That's fine for learning, but not for real data.
<h1>アプリスクリーンショット</h1>
<h2>空っぽホームページ</h2>
<img width="335" height="381" alt="Screenshot 2026-12-04 234741" src="https://github.com/user-attachments/assets/a2f74f04-93d9-48eb-908b-cd0d4da86fea" />

<h2>ファイルアプロードする後</h2>
<img width="346" height="390" alt="Screenshot 2026-12-04 234812" src="https://github.com/user-attachments/assets/25191a64-fefa-45d7-8286-84f0a48a80d9" />

<h2>アプロードボタン押した後</h2>
<img width="427" height="403" alt="Screenshot 2026-12-04 234826" src="https://github.com/user-attachments/assets/b903cb4a-5231-4ef0-9707-90c4f63fe611" />

<h2>Delete押す後</h2>
<img width="416" height="384" alt="Screenshot 2026-12-04 234843" src="https://github.com/user-attachments/assets/cb83b1be-ad0f-4c52-8d77-9d92346cf8d5" />



