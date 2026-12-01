# --- Languages -------------------------------------------------------------

hook -group user-lsp global BufSetOption filetype=python %{
    set-option buffer lsp_servers %{
        [pylsp]
        root_globs = ["pyproject.toml", "setup.py", "requirements.txt", ".git", ".hg"]
        settings_section = "_"
        [pylsp.settings._]
        # Ruff does linting/formatting; keep pylsp for completion/navigation.
        "pylsp.plugins.pyflakes.enabled" = false
        "pylsp.plugins.pycodestyle.enabled" = false
        "pylsp.plugins.pylint.enabled" = false
        "pylsp.plugins.black.enabled" = false
        "pylsp.plugins.autopep8.enabled" = false
        "pylsp.plugins.yapf.enabled" = false
    }

    # Add Ruff as a second server for the same buffer.
    set-option -add buffer lsp_servers %{
        [ruff]
        root_globs = ["pyproject.toml", "ruff.toml", ".ruff.toml", ".git", ".hg"]
        args = ["server"]

        # Ruff defaults are already fixAll = true, organizeImports = true.
        # To customize, settings must be nested under "settings" for `ruff server`:
        # settings_section = "_"
        # [ruff.settings._.settings]
        # lineLength = 100
        # [ruff.settings._.settings.lint]
        # select = ["E", "F", "I"]
    }
}

hook -group user-lsp global BufSetOption filetype=xml %{
    set-option buffer lsp_servers %{
        [lemminx]
        root_globs = [".git", "mvnw"]
    }
}

hook -group user-lsp global BufSetOption filetype=markdown %{
    set-option buffer lsp_servers %{
        [zk]
        root_globs = [".zk"]
        command = "/home/cydu/workspace/zk/zk"
        args = ["lsp", "--log", "/tmp/zk-lsp.log"]
    }
}


