class XiaohongshuHotNotesError(Exception):
    """Base exception for the project."""


class ConfigurationError(XiaohongshuHotNotesError):
    """Raised when configuration is invalid."""


class AdapterUnavailableError(XiaohongshuHotNotesError):
    """Raised when an adapter exists structurally but is not usable yet."""


class CollectionError(XiaohongshuHotNotesError):
    """Raised when note collection fails."""


class AnalysisError(XiaohongshuHotNotesError):
    """Raised when analysis fails."""


class FormattingError(XiaohongshuHotNotesError):
    """Raised when report formatting fails."""
