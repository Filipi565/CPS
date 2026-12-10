from typing import (
    Sequence,
    TypeVar,
    SupportsIndex,
    Iterator,
    Any,
    overload
)

_T = TypeVar("_T")

class DeferredGeneratorList(Sequence[_T]):
    def __init__(self, generator: Iterator[_T]):
        self.gen = generator
        self._elements = []

    def __eq__(self, other):
        return list(self) == other

    @overload
    def __getitem__(self, key: SupportsIndex) -> _T: ...
    @overload
    def __getitem__(self, key: slice) -> list[_T]: ...

    def __getitem__(self, key) -> Any:
        # We only allow querying with indexes.
        if not isinstance(key, (int, slice)):
            raise TypeError("Key must be either a slice or int.")

        # Convert int keys to slice
        if isinstance(key, int):
            key_slice = slice(key, key + 1, 1)
        else:
            key_slice = key

        # Generate all elements up to the final item
        while len(self._elements) < key_slice.stop:
            try:
                next_item = next(self.gen)
            except StopIteration:
                # If we can't find enough elements for the slice, raise an IndexError
                raise IndexError
            else:
                self._elements.append(next_item)

        return self._elements[key]

    def __iter__(self):
        """Custom iterator for dynamically generated list."""
        iter_index = 0
        while True:
            try:
                curr_item = self[iter_index]
            except IndexError:
                return
            else:
                yield curr_item
                iter_index += 1

    def __next__(self) -> _T:
        """Fetch next element in iterator."""
        try:
            curr_element = self[self.iter_index]
        except IndexError:
            raise StopIteration
        self.iter_index += 1
        return curr_element  # noqa:R504

    def __len__(self) -> int:
        """Return length of list of all items."""
        self.generate_all()
        return len(self._elements)

    def __repr__(self) -> str:
        """String representation of all items."""
        self.generate_all()
        return str(self._elements)

    def __reversed__(self) -> Iterator[_T]:
        self.generate_all()
        return super().__reversed__()

    def generate_all(self) -> None:
        """Generate all items."""
        while True:
            try:
                next_item = next(self.gen)
            except StopIteration:
                break
            else:
                self._elements.append(next_item)