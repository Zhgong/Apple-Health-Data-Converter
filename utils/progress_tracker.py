"""Progress tracking utilities."""

from tqdm import tqdm
import psutil
import os


class ProgressTracker:
    """Track progress and memory usage during conversion."""

    def __init__(self, total_size_bytes=None, description="Processing"):
        """Initialize progress tracker.

        Args:
            total_size_bytes: Total file size in bytes for percentage calculation
            description: Description to show in progress bar
        """
        self.total_size_bytes = total_size_bytes
        self.description = description
        self.progress_bar = None
        self.records_processed = 0
        self.process = psutil.Process(os.getpid())
        self.initial_memory = self.get_memory_mb()

    def start(self, total=None):
        """Start the progress bar.

        Args:
            total: Total number of items (optional, uses file size if not provided)
        """
        if total is None and self.total_size_bytes:
            total = self.total_size_bytes

        self.progress_bar = tqdm(
            total=total,
            desc=self.description,
            unit='B' if self.total_size_bytes else 'records',
            unit_scale=True,
            unit_divisor=1024 if self.total_size_bytes else 1000,
        )

    def update(self, n=1):
        """Update progress.

        Args:
            n: Number of items/bytes processed
        """
        if self.progress_bar:
            self.progress_bar.update(n)
        self.records_processed += n if not self.total_size_bytes else 0

    def set_postfix(self, **kwargs):
        """Set postfix information."""
        if self.progress_bar:
            self.progress_bar.set_postfix(**kwargs)

    def get_memory_mb(self):
        """Get current memory usage in MB."""
        return self.process.memory_info().rss / 1024 / 1024

    def get_memory_delta_mb(self):
        """Get memory usage increase since start."""
        return self.get_memory_mb() - self.initial_memory

    def close(self):
        """Close the progress bar."""
        if self.progress_bar:
            self.progress_bar.close()


class MultiProgressTracker:
    """Track multiple progress bars for different data types."""

    def __init__(self):
        """Initialize multi-progress tracker."""
        self.trackers = {}
        self.counters = {}

    def add_tracker(self, name, description):
        """Add a new tracker.

        Args:
            name: Identifier for the tracker
            description: Description to show
        """
        self.trackers[name] = description
        self.counters[name] = 0

    def increment(self, name, n=1):
        """Increment a counter.

        Args:
            name: Tracker name
            n: Amount to increment
        """
        if name not in self.counters:
            self.counters[name] = 0
        self.counters[name] += n

    def get_stats(self):
        """Get statistics for all trackers."""
        return self.counters.copy()

    def print_summary(self):
        """Print a summary of all counters."""
        print("\n=== Processing Summary ===")
        for name, count in sorted(self.counters.items()):
            description = self.trackers.get(name, name)
            print(f"{description}: {count:,}")
