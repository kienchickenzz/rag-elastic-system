"""
Pipeline orchestrator for executing steps in sequence.

Module này implement Pipeline pattern để điều phối
việc thực thi các PipelineStep theo thứ tự.
"""
import logging
from typing import List

from src.rag.core.context import PipelineContext
from src.rag.core.step.base import PipelineStep

logger = logging.getLogger("app")


class Pipeline:
    """
    Orchestrates execution of pipeline steps.

    Pipeline quản lý danh sách các steps và thực thi chúng
    theo thứ tự, truyền context qua mỗi step.
    """

    def __init__(self, name: str = "default"):
        """
        Khởi tạo Pipeline.

        Args:
            name (str): Tên của pipeline cho logging.
        """
        self.name = name
        self.steps: List[PipelineStep] = []

    def add_step(self, step: PipelineStep) -> "Pipeline":
        """
        Add a step to the pipeline. Returns self for chaining.

        Args:
            step (PipelineStep): Step cần thêm vào pipeline.

        Returns:
            Pipeline: Self để hỗ trợ method chaining.
        """
        self.steps.append(step)
        return self

    def execute(self, context: PipelineContext) -> PipelineContext:
        """
        Execute all steps in sequence.

        Args:
            context (PipelineContext): Context ban đầu.

        Returns:
            PipelineContext: Context sau khi tất cả steps đã chạy.
        """
        logger.info(f"Starting pipeline '{self.name}' with {len(self.steps)} steps")

        for step in self.steps:
            if not step.can_execute(context):
                logger.info(f"Skipping step '{step.name}' (condition not met)")
                continue

            try:
                logger.info(f"Executing step: {step.name}")
                context = step.execute(context)
                logger.info(f"Step '{step.name}' completed")
            except Exception as e:
                logger.error(f"Step '{step.name}' failed: {e}")
                context = step.on_error(context, e)
                if self._is_critical_error(step, e):
                    break

        logger.info(f"Pipeline '{self.name}' completed")
        return context

    def _is_critical_error(self, step: PipelineStep, error: Exception) -> bool:
        """
        Determine if error should stop pipeline.

        Args:
            step (PipelineStep): Step đã gây ra lỗi.
            error (Exception): Exception đã xảy ra.

        Returns:
            bool: True nếu nên dừng pipeline.
        """
        return step.name in ["FetchStep"]
