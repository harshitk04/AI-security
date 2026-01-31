"""
Sidebar UI Component (Refactored – Pure UI Logic)
Responsible for rendering sidebar UI such as agent status, navigation, and settings
"""

import streamlit as st
from typing import Dict, Any, List, Optional, Callable
from frontend.web.utils.constants import (
    AGENTS_INFO,
    CSS_CLASS_AGENT_STATUS,
    CSS_CLASS_STATUS_ACTIVE,
    CSS_CLASS_STATUS_COMPLETED,
    COMPANY_LINK
)
from src.utils.agents import AgentManager


class SidebarComponent:
    """Sidebar UI component"""

    def __init__(self):
        """Initialize the component"""
        pass

    def render_agent_status(
        self,
        container,
        active_agent: Optional[str] = None,
        completed_agents: Optional[List[str]] = None
    ):
        """Display agent status

        Args:
            container: Container to render into
            active_agent: Currently active agent
            completed_agents: List of completed agents
        """
        if completed_agents is None:
            completed_agents = []

        # Manage placeholders
        if "agent_status_placeholders" not in st.session_state:
            st.session_state.agent_status_placeholders = {}

        # Check if initial UI state should be preserved
        is_initial_ui = st.session_state.get("keep_initial_ui", True)

        # Render status for each agent
        for agent in AGENTS_INFO:
            agent_id = agent["id"]
            agent_name = agent["name"]
            agent_icon = agent["icon"]

            # Create placeholder if it doesn't exist
            if agent_id not in st.session_state.agent_status_placeholders:
                st.session_state.agent_status_placeholders[agent_id] = container.empty()

            status_class = ""

            if not is_initial_ui:
                # Active agent (currently running)
                if agent_id == active_agent:
                    status_class = CSS_CLASS_STATUS_ACTIVE
                # Completed agent
                elif agent_id in completed_agents:
                    status_class = CSS_CLASS_STATUS_COMPLETED

            # Update agent status UI
            st.session_state.agent_status_placeholders[agent_id].html(
                f"<div class='{CSS_CLASS_AGENT_STATUS} {status_class}'>"
                f"<div>{agent_icon} {agent_name}</div>"
                f"</div>"
            )

    def render_model_info(self, model_info: Optional[Dict[str, Any]] = None):
        """Display currently selected model information

        Args:
            model_info: Model information dictionary
        """
        if model_info:
            model_name = model_info.get("display_name", "Unknown Model")
            provider = model_info.get("provider", "Unknown")

            is_dark = st.session_state.get("dark_mode", True)

            if is_dark:
                bg_color = "#1a1a1a"
                border_color = "#333333"
                text_color = "#ffffff"
                subtitle_color = "#888888"
                icon_color = "#4a9eff"
            else:
                bg_color = "#f8f9fa"
                border_color = "#e9ecef"
                text_color = "#212529"
                subtitle_color = "#6c757d"
                icon_color = "#0d6efd"

            st.markdown(
                f"""
                <div style="
                    background: {bg_color};
                    border: 1px solid {border_color};
                    border-radius: 8px;
                    padding: 12px 16px;
                    margin: 8px 0;
                    display: flex;
                    align-items: center;
                    gap: 12px;
                ">
                    <div style="color: {icon_color}; font-size: 18px;">🤖</div>
                    <div style="flex: 1; min-width: 0;">
                        <div style="
                            color: {text_color};
                            font-weight: 600;
                            font-size: 14px;
                            white-space: nowrap;
                            overflow: hidden;
                            text-overflow: ellipsis;
                        ">{model_name}</div>
                        <div style="
                            color: {subtitle_color};
                            font-size: 12px;
                            opacity: 0.8;
                        ">{provider}</div>
                    </div>
                    <div style="
                        width: 8px;
                        height: 8px;
                        background: #10b981;
                        border-radius: 50%;
                    "></div>
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            is_dark = st.session_state.get("dark_mode", True)

            if is_dark:
                bg_color = "#1a1a1a"
                border_color = "#444444"
                text_color = "#888888"
                icon_color = "#666666"
            else:
                bg_color = "#f8f9fa"
                border_color = "#dee2e6"
                text_color = "#6c757d"
                icon_color = "#adb5bd"

            st.markdown(
                f"""
                <div style="
                    background: {bg_color};
                    border: 1px dashed {border_color};
                    border-radius: 8px;
                    padding: 12px 16px;
                    margin: 8px 0;
                    display: flex;
                    align-items: center;
                    gap: 12px;
                    opacity: 0.7;
                ">
                    <div style="color: {icon_color}; font-size: 18px;">🤖</div>
                    <div>
                        <div style="color: {text_color}; font-size: 14px;">
                            No Model Selected
                        </div>
                        <div style="color: {text_color}; font-size: 12px; opacity: 0.6;">
                            Choose a model to start
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    def render_navigation_buttons(self, callbacks: Dict[str, Callable] = None):
        """Render navigation buttons

        Args:
            callbacks: Button click callbacks
        """
        callbacks = callbacks or {}

        if st.button("🔁 Change Model", use_container_width=True):
            callbacks.get("on_change_model", lambda: st.switch_page("streamlit_app.py"))()

        if st.button("📋 Chat History", use_container_width=True):
            callbacks.get(
                "on_chat_history",
                lambda: st.switch_page("pages/02_Chat_History.py")
            )()

        if st.button("✨ New Chat", use_container_width=True):
            if "on_new_chat" in callbacks:
                callbacks["on_new_chat"]()

    def render_settings_section(self, callbacks: Dict[str, Callable] = None):
        """Render settings section

        Args:
            callbacks: Settings callbacks
        """
        callbacks = callbacks or {}

        st.markdown("### ⚙️ Settings")

        # Theme toggle
        if "on_theme_toggle" in callbacks:
            theme_manager = st.session_state.get("theme_manager")
            if theme_manager:
                theme_manager.create_theme_toggle(st)

        # Debug mode
        current_debug = st.session_state.get("debug_mode", False)
        debug_mode = st.checkbox("🐞 Debug Mode", value=current_debug)

        if debug_mode != current_debug:
            if "on_debug_mode_change" in callbacks:
                callbacks["on_debug_mode_change"](debug_mode)

    def render_session_stats(self, stats: Dict[str, Any]):
        """Display session statistics

        Args:
            stats: Session statistics data
        """
        with st.expander("📊 Session Stats", expanded=False):
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Messages", stats.get("messages_count", 0))
                st.metric("Events", stats.get("events_count", 0))
            with col2:
                st.metric("Steps", stats.get("steps_count", 0))
                st.metric("Time", f"{stats.get('elapsed_time', 0)}s")

    def render_debug_info(self, debug_info: Dict[str, Any]):
        """Display debug information

        Args:
            debug_info: Debug data
        """
        if not st.session_state.get("debug_mode"):
            return

        with st.expander("🔍 Debug Info", expanded=False):
            st.markdown("**Session Info:**")
            session_info = {
                "user_id": debug_info.get("user_id", "Not set"),
                "thread_id": (
                    debug_info.get("thread_id", "Not set")[:8] + "..."
                    if len(debug_info.get("thread_id", "")) > 8
                    else debug_info.get("thread_id", "Not set")
                ),
            }
            st.json(session_info)

            if "logging" in debug_info:
                st.markdown("**Logging Info:**")
                st.json(debug_info["logging"])

    def render_complete_sidebar(
        self,
        model_info: Optional[Dict[str, Any]] = None,
        active_agent: Optional[str] = None,
        completed_agents: Optional[List[str]] = None,
        session_stats: Optional[Dict[str, Any]] = None,
        debug_info: Optional[Dict[str, Any]] = None,
        callbacks: Optional[Dict[str, Callable]] = None
    ):
        """Render the complete sidebar

        Args:
            model_info: Model information
            active_agent: Active agent ID
            completed_agents: Completed agents
            session_stats: Session statistics
            debug_info: Debug information
            callbacks: Callback functions
        """
        with st.sidebar:
            agents_container = st.container()
            self.render_agent_status(
                agents_container,
                active_agent,
                completed_agents
            )

            st.divider()
            self.render_model_info(model_info)
            st.divider()
            self.render_navigation_buttons(callbacks)
            st.divider()
            self.render_settings_section(callbacks)

            if session_stats:
                self.render_session_stats(session_stats)

            if debug_info:
                self.render_debug_info(debug_info)

    def hide_sidebar(self):
        """Hide the sidebar using CSS"""
        st.markdown(
            """
            <style>
                [data-testid="stSidebarNav"] {
                    display: none;
                }

                section[data-testid="stSidebar"] {
                    display: none !important;
                }

                .main .block-container {
                    padding-left: 1rem;
                    padding-right: 1rem;
                    max-width: none;
                }
            </style>
            """,
            unsafe_allow_html=True
        )

    def show_back_button(
        self,
        callback: Callable = None,
        text: str = "← Back"
    ) -> bool:
        """Display back button

        Args:
            callback: Click callback
            text: Button text

        Returns:
            bool: Whether button was clicked
        """
        if st.button(text, use_container_width=True):
            if callback:
                callback()
            return True
        return False
