# Azure DevOps — where to comment and approve

## PR locations

| Tab | Use |
|-----|-----|
| **Overview** | Whole-PR comment + **Approve** vote |
| **Files** | Line/hunk comments on Terraform, tfvars, zip |
| **Checks** | TF plan build logs (paste URL into review comment) |

## Post review text + record approval

1. **Overview** → scroll to comment box.
2. Paste **Suggested ADO comment** from the agent.
3. Dropdown beside **Comment** → choose **Approve** or **Approve with suggestions** (not Comment alone).
4. Submit.

Shortcut: **Reviewers** panel → your name → **Approve**.

## Common mistake

Thread status **Active** with review text = discussion only. Reviewers must still show **Approved** before your vote counts.

## Formal approve after an earlier comment

- **Reviewers** → **Approve**, or
- New Overview comment: *“Formal approve — see comment above.”* with dropdown **Approve**.