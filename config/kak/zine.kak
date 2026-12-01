# --- Zine filetypes -------------------------------------------------------
hook global BufCreate .*\.ziggy$         %{ set-option buffer filetype ziggy }
hook global BufCreate .*\.ziggy-schema$  %{ set-option buffer filetype ziggy_schema }
hook global BufCreate .*\.smd$           %{ set-option buffer filetype supermd }
hook global BufCreate .*\.shtml$         %{ set-option buffer filetype superhtml }

# --- Editing helpers ------------------------------------------------------
# KTS provides highlighting, not indentation, so reuse the built-in modules.
hook -group zine-edit global WinSetOption filetype=supermd %{
    require-module markdown
    hook window ModeChange pop:insert:.* -group supermd-trim-indent markdown-trim-indent
    hook window InsertChar \n -group supermd-insert markdown-insert-on-new-line
    hook window InsertChar \n -group supermd-indent markdown-indent-on-new-line
    hook -once -always window WinSetOption filetype=.* %{ remove-hooks window supermd-.+ }
}

hook -group zine-edit global WinSetOption filetype=superhtml %{
    require-module html
    hook window ModeChange pop:insert:.* -group superhtml-trim-indent html-trim-indent
    hook window InsertChar '>' -group superhtml-indent html-indent-on-greater-than
    hook window InsertChar \n -group superhtml-indent html-indent-on-new-line
    hook -once -always window WinSetOption filetype=.* %{ remove-hooks window superhtml-.+ }
}

# --- LSP ------------------------------------------------------------------

hook -group zine-lsp global BufSetOption filetype=ziggy %{
    set-option buffer lsp_servers %{
        [ziggy]
        root_globs = ["zine.ziggy", ".git", ".hg"]
        args = ["lsp"]
    }
}

hook -group zine-lsp global BufSetOption filetype=ziggy_schema %{
    set-option buffer lsp_servers %{
        [ziggy-schema]
        command = "ziggy"
        root_globs = ["zine.ziggy", ".git", ".hg"]
        args = ["lsp", "--schema"]
    }
}

hook -group zine-lsp global BufSetOption filetype=superhtml %{
    set-option buffer lsp_servers %{
        [superhtml]
        root_globs = ["zine.ziggy", ".git", ".hg"]
        args = ["lsp"]
    }
}


# Highlighting: Kakoune has no tree-sitter, so reuse the closest built-ins.
# hook -group zine-highlight global WinSetOption filetype=(ziggy|ziggy_schema) %{
#     require-module zig
#     add-highlighter window/ziggy ref zig
#     # Ziggy struct fields: ".name ="
#     add-highlighter window/ziggy-fields regex '^\h*(\.[A-Za-z_][A-Za-z0-9_]*)\h*=' 1:attribute
#     hook -once -always window WinSetOption filetype=.* %{
#         remove-highlighter window/ziggy-fields
#         remove-highlighter window/ziggy
#     }
# }
# 
# hook -group zine-highlight global WinSetOption filetype=supermd %{
#     require-module markdown
#     hook window ModeChange pop:insert:.* -group supermd-trim-indent markdown-trim-indent
#     hook window InsertChar \n -group supermd-insert markdown-insert-on-new-line
#     hook window InsertChar \n -group supermd-indent markdown-indent-on-new-line
#     add-highlighter window/supermd ref markdown
#     markdown-load-languages '%'
#     hook -group supermd-languages window NormalIdle .* %{ markdown-load-languages gtGbGl }
#     hook -group supermd-languages window InsertIdle .* %{ markdown-load-languages gtGbGl }
#     hook -once -always window WinSetOption filetype=.* %{
#         remove-hooks window supermd-.+
#         remove-highlighter window/supermd
#     }
# }
# 
#hook -group zine-highlight global WinSetOption filetype=superhtml %{
#    require-module html
#    hook window ModeChange pop:insert:.* -group superhtml-trim-indent html-trim-indent
#    hook window InsertChar '>' -group superhtml-indent html-indent-on-greater-than
#    hook window InsertChar \n -group superhtml-indent html-indent-on-new-line
#    add-highlighter window/superhtml ref html
#    hook -once -always window WinSetOption filetype=.* %{
#        remove-hooks window superhtml-.+
#        remove-highlighter window/superhtml
#    }
#}
#
