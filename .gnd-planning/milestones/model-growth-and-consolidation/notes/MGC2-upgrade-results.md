# Cross-version recovery, December 1

Before the change, the authored-root backend acceptance case on ed7adf10 installed a version 2 unequal-name destination. A second run submitted the same reviewed group and interrupted the atomic rename after recording its durable intent. Both controls passed on that base.

After the change, the public decision driver returned already-published for the first installation. SHA-256 inventories of all 26 files matched before and after. Appending one byte to the global model rendering made recovery refuse. Restoring the original bytes restored the inventory.

For the uninstalled intent, v2 recovery exited 3 asking for display_name. Migrating that choice to version 3 gave a new preview. Publish without a fresh approval exited 3. After exact approval, recovery still refused the old intent. Explicit publish installed the newly approved destination. These observations use the same physical directories and journals on both revisions, so the original receipts and approvals retained their path bindings.

The initial implementation refused an idempotent repeat of publish on the installed v2 group. After the repair, running publish against the original pre-change installation returned already-published. A new public regression also tests that differing choices cannot acquire that receipt.
