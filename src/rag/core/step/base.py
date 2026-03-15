"""
Base class for pipeline steps (Command pattern).

Định nghĩa interface PipelineStep mà tất cả các step phải implement.
"""
from abc import ABC, abstractmethod

from src.rag.core.context import PipelineContext


class PipelineStep(ABC):
    """
    Base class for pipeline steps.

    Mỗi step trong pipeline phải implement interface này.
    Sử dụng Command pattern để encapsulate mỗi bước xử lý.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Step name for logging.

        Returns:
            str: Tên của step.
        """
        pass

    @abstractmethod
    def execute(self, context: PipelineContext) -> PipelineContext:
        """
        Execute the step, modifying context.

        Args:
            context (PipelineContext): Context hiện tại.

        Returns:
            PipelineContext: Context đã được modify.
        """
        pass

    def can_execute(self, context: PipelineContext) -> bool:
        """
        Check if step should run. Override for conditional steps.

        Args:
            context (PipelineContext): Context hiện tại.

        Returns:
            bool: True nếu step nên chạy.
        """
        return True

    def on_error(self, context: PipelineContext, error: Exception) -> PipelineContext:
        """
        Handle errors. Override for custom error handling.

        Args:
            context (PipelineContext): Context hiện tại.
            error (Exception): Exception đã xảy ra.

        Returns:
            PipelineContext: Context sau khi handle error.
        """
        context.add_error(f"{self.name}: {str(error)}")
        return context
