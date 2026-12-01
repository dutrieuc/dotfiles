sudo pacman -Syu base-devel kakoune ripgrep fd bat ttf-meslo-nerd-font-powerlevel10k crystal shards jq broot fzf zsh-syntax-highlighting gnome-keyring libsecret yay python-lsp-black
yay -S lemminx catppuccin-gtk-theme-mocha kvantum-theme-catppuccin-git catppuccin-cursors-mocha 

# TODO in pamac pip install python-lsp-server python-lsp-black pyflakes mccabe pycodestyle rope

broot --install
cd repositories/kakoune.cr/
make install
git clone https://github.com/andreyorst/plug.kak.git $HOME/.config/kak/plugins/plug.kak
