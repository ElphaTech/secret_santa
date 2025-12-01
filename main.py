import json
import os
from textual.app import App, ComposeResult
from textual.screen import Screen
from textual.widgets import Header, Footer, Input, Button, Label, TextArea, Static
from textual.containers import Vertical, Center, Horizontal

# --- Persistence Setup ---
DATA_FILE = "user_data.json"

# Default initial structure if the file doesn't exist
DEFAULT_DATA_STORE = {
    "credentials": {
        "user": "pass",
        "admin": "12345",
        "santa": "secret"  # New user for the ring
    },
    "targets": {
        # Secret Santa assignments (user -> target)
        "user": "admin",
        "admin": "santa",
        "santa": "user"
    },
    "wishlists": {
        # Unique editable data per user (initial wishlists)
        "user": "1. New pair of wool socks\n2. A good book on Textualize\n3. Hot chocolate mix",
        "admin": "1. A custom mechanical keyboard\n2. Noise-cancelling headphones\n3. A fancy cheese board",
        "santa": "1. A gift card for a local coffee shop\n2. A warm scarf\n3. A funny desk gadget",
    }
}


def load_full_data():
    """Loads all data from the JSON file or returns the default structure."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            try:
                # Load existing data
                data = json.load(f)

                # Ensure all top-level keys exist (for robustness)
                data.setdefault(
                    "credentials", DEFAULT_DATA_STORE["credentials"])
                data.setdefault("targets", DEFAULT_DATA_STORE["targets"])
                data.setdefault("wishlists", DEFAULT_DATA_STORE["wishlists"])
                return data

            except json.JSONDecodeError:
                # If file is corrupt, write default data and return it
                print(f"Warning: Corrupt {
                      DATA_FILE} found. Recreating with default data.")
                save_full_data(DEFAULT_DATA_STORE)
                return DEFAULT_DATA_STORE

    # If file doesn't exist, create it with default data and return it
    print(f"Info: {DATA_FILE} not found. Creating file with default users.")
    save_full_data(DEFAULT_DATA_STORE)
    return DEFAULT_DATA_STORE


def save_full_data(data):
    """Saves the entire data dictionary to the JSON file."""
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)


# Load the data store once when the script starts
DATA_STORE = load_full_data()
USERS = DATA_STORE["credentials"]
TARGETS = DATA_STORE["targets"]
# In-memory reference to the editable data
WISHILISTS = DATA_STORE["wishlists"]

# --- Screens ---


class LoginScreen(Screen):
    """The screen for user authentication."""

    BINDINGS = [
        ("ctrl+q", "quit", "Quit"),
    ]

    def compose(self) -> ComposeResult:
        yield Center(
            Vertical(
                Static("🎄 Secret Santa Login", classes="title"),
                Input(id="username",
                      placeholder="Username (Try 'user', 'admin', or 'santa')"),
                Input(id="password", placeholder="Password", password=True),
                Button("Log In", id="login_button", variant="primary"),
                Static("", id="login_status", classes="status"),
                classes="form-container"
            )
        )
        yield Header()
        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handles the Login button press."""
        if event.button.id == "login_button":
            username_input = self.query_one("#username", Input)
            password_input = self.query_one("#password", Input)
            status_label = self.query_one("#login_status", Static)

            username = username_input.value
            password = password_input.value

            # Authenticate against the dynamically loaded USERS dictionary
            if username in USERS and USERS[username] == password:
                status_label.update(
                    "[bold green]Login Successful! Loading data...[/bold green]")
                # Push the data screen and pass the username to it
                self.app.push_screen(DataScreen(username=username))
            else:
                status_label.update(
                    "[bold red]Invalid username or password.[/bold red]")


class DataScreen(Screen):
    """The screen where the user can view and edit their unique data."""

    BINDINGS = [
        ("ctrl+s", "save_data", "Save My Wishlist"),
        ("ctrl+l", "app.pop_screen", "Logout"),
    ]

    def __init__(self, username: str, name: str | None = None, id: str | None = None, classes: str | None = None):
        super().__init__(name=name, id=id, classes=classes)
        self.username = username
        # Determine the user's Secret Santa target
        self.gifting_target = TARGETS.get(self.username, "Unknown")

    def compose(self) -> ComposeResult:
        # Load the user's current data (their own wishlist)
        my_wishlist = WISHILISTS.get(self.username, "")

        # Load the target's data (read-only wishlist)
        target_wishlist = WISHILISTS.get(
            self.gifting_target, "Target's wishlist is empty or target user not found.")

        yield Vertical(
            Static(f"🎄 Secret Santa Central for [bold cyan]{
                   self.username}[/bold cyan]", classes="title-data"),
            Label("Use Ctrl+S to save your own list, Ctrl+L to log out."),

            Horizontal(
                # LEFT SIDE: My Own Wishlist (Editable)
                Vertical(
                    Static("🎁 Your Own Wishlist (Editable)",
                           classes="subtitle-left"),
                    TextArea(
                        id="my_wishlist_field",
                        text=my_wishlist,
                        placeholder="Type your secret santa wishlist here...",
                        classes="textarea"
                    ),
                    Center(
                        Button("Save My Wishlist (Ctrl+S)", id="save_button",
                               variant="success", classes="save-button"),
                    ),
                    classes="half-panel"
                ),

                # RIGHT SIDE: Target's Wishlist (Read-Only)
                Vertical(
                    Static(f"🎅 Your Target: [bold magenta]{self.gifting_target.upper(
                    )}[/bold magenta]'s Wishlist (Read-Only)", classes="subtitle-right"),
                    TextArea(
                        id="target_wishlist_field",
                        text=target_wishlist,
                        read_only=True,
                        classes="textarea read-only"
                    ),
                    classes="half-panel"
                ),
                classes="data-container-split"
            ),
            Static("[green]Data loaded. Ready to save.[/green]",
                   id="save_status", classes="status"),
            classes="full-container"
        )
        yield Header()
        yield Footer()

    def action_save_data(self):
        """Action handler for Ctrl+S binding."""
        # This calls the button handler to ensure the save logic runs
        self.on_button_pressed(Button.Pressed(
            self.query_one("#save_button", Button)))

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handles the Save button press."""
        if event.button.id == "save_button":
            my_textarea = self.query_one("#my_wishlist_field", TextArea)
            status_label = self.query_one("#save_status", Static)

            # 1. Update the in-memory store (WISHILISTS is a reference inside DATA_STORE)
            WISHILISTS[self.username] = my_textarea.text

            # 2. Save the full DATA_STORE structure to the file
            try:
                save_full_data(DATA_STORE)
                status_label.update(
                    "[bold green]Your wishlist saved successfully![/bold green]")
            except Exception as e:
                status_label.update(
                    f"[bold red]Error saving data: {e}[/bold red]")


# --- App Class ---

class UserPersistenceApp(App):
    """The main Textual application."""

    CSS = """
    Screen {
        background: #1e1e2e; /* Dark background */
        color: #cdd6f4;
    }
    .title {
        text-align: center;
        margin-bottom: 2;
        padding: 1;
        text-style: bold;
        color: #89b4fa; /* Blue title color */
    }
    .title-data {
        text-align: center;
        margin-bottom: 1;
        padding: 1;
        text-style: bold;
        color: #a6e3a1; /* Green title color */
    }
    .form-container {
        width: 80%;
        max-width: 50;
        padding: 2;
        border: heavy #45475a;
        background: #282a36;
        height: auto;
    }
    .status {
        margin-top: 1;
        text-align: center;
    }
    #username, #password {
        margin-bottom: 1;
        background: #313244;
        color: #cdd6f4;
    }
    #login_button {
        width: 100%;
        margin-top: 1;
    }

    /* Secret Santa Specific Layout */
    .full-container {
        width: 95%;
        height: 90%;
        max-width: 120;
        padding: 1;
        border: heavy #45475a;
        background: #282a36;
        align: center middle;
    }
    .data-container-split {
        width: 100%;
        height: 100%;
        /* FIXED: Changed to two valid alignment values */
        align: center top; 
    }
    .half-panel {
        width: 50%;
        height: 100%;
        padding: 1 2;
    }
    .subtitle-left {
        text-align: center;
        text-style: bold;
        color: #f5e0dc; /* Rosewater */
        padding: 0 0 1 0;
    }
    .subtitle-right {
        text-align: center;
        text-style: bold;
        color: #b4befe; /* Lavender */
        padding: 0 0 1 0;
    }
    .textarea {
        height: 100%;
        min-height: 10;
        max-height: 80%;
        margin-top: 0;
        margin-bottom: 1;
        border: solid #45475a;
        background: #313244;
        color: #cdd6f4;
        padding: 1;
        /* FIXED: Removed unsupported 'resize: none;' */
    }
    .read-only {
        border: solid #6c7086; /* Gray border for read-only */
        opacity: 0.8;
    }
    .save-button {
        width: 80%;
        margin-top: 1;
    }
    Label {
        color: #fab387; /* Orange hint color */
        margin-bottom: 1;
        text-align: center;
        width: 100%;
    }
    """

    def on_mount(self) -> None:
        """Mounts the initial screen (LoginScreen) when the app starts."""
        self.push_screen(LoginScreen())


if __name__ == "__main__":
    app = UserPersistenceApp()
    app.run()
