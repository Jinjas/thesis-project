from typing import Any, Callable, Generic, IO, Iterable, Iterator, List, Mapping, Sequence, TypeVar


_LeafT = TypeVar("_LeafT")
_ReturnT = TypeVar("_ReturnT")


class LarkError(Exception):
    pass


class ConfigurationError(LarkError):
    pass


class GrammarError(LarkError):
    pass


class ParseError(LarkError):
    pass


class LexError(LarkError):
    pass


class UnexpectedInput(ParseError):
    line: int
    column: int
    pos_in_stream: int
    state: Any
    considered_rules: Any

    def get_context(self, text: str, span: int = ...) -> str: ...
    def match_examples(self, parse_fn: Callable[[str], Any], examples: Mapping[str, Sequence[str]]) -> str | None: ...
    def accepts(self) -> set[str]: ...


class UnexpectedCharacters(UnexpectedInput, LexError):
    seq: str
    lex_pos: int
    char: str

    def __init__(self, seq: str, lex_pos: int, line: int, column: int, allowed: Iterable[str] | None = ..., considered_tokens: Iterable[str] | None = ..., state: Any = ..., token_history: Sequence["Token"] | None = ..., terminals_by_name: Mapping[str, "TerminalDef"] | None = ...) -> None: ...


class UnexpectedToken(UnexpectedInput):
    token: "Token"
    expected: set[str]
    considered_rules: Any
    interactive_parser: "InteractiveParser | None"

    def __init__(self, token: "Token", expected: Iterable[str], considered_rules: Any = ..., state: Any = ..., interactive_parser: "InteractiveParser | None" = ...) -> None: ...
    def get_example_matches(self, parse_fn: Callable[[str], Any], examples: Mapping[str, Sequence[str]]) -> str | None: ...


class UnexpectedEOF(UnexpectedInput):
    expected: set[str]

    def __init__(self, expected: Iterable[str], state: Any = ...) -> None: ...


class Token(str):
    type: str
    start_pos: int | None
    end_pos: int | None
    line: int | None
    end_line: int | None
    column: int | None
    end_column: int | None
    value: str

    @classmethod
    def new_borrow_pos(cls, type: str, value: str, borrow_t: "Token") -> "Token": ...
    @classmethod
    def update(cls, token: "Token", type: str | None = ..., value: str | None = ...) -> "Token": ...
    @classmethod
    def new_borrow_pos_add_pos(cls, type: str, value: str, borrow_t: "Token", pos: int) -> "Token": ...
    def __reduce__(self) -> tuple[Any, tuple[Any, ...]]: ...


class Meta:
    empty: bool
    line: int | None
    column: int | None
    start_pos: int | None
    end_line: int | None
    end_column: int | None
    end_pos: int | None
    container_line: int | None
    container_column: int | None
    container_end_line: int | None
    container_end_column: int | None

    def __init__(self) -> None: ...


class Tree(Generic[_LeafT]):
    data: str
    children: list[_LeafT | "Tree[_LeafT]"]

    def __init__(self, data: str, children: list[_LeafT | "Tree[_LeafT]"], meta: Meta | None = ...) -> None: ...
    @property
    def meta(self) -> Meta: ...
    def pretty(self, indent_str: str = ...) -> str: ...
    def expand_kids_by_data(self, *data_values: str) -> bool: ...
    def iter_subtrees(self) -> Iterator["Tree[_LeafT]"]: ...
    def iter_subtrees_topdown(self) -> Iterator["Tree[_LeafT]"]: ...
    def find_pred(self, pred: Callable[["Tree[_LeafT]"], bool]) -> Iterator["Tree[_LeafT]"]: ...
    def find_data(self, data: str) -> Iterator["Tree[_LeafT]"]: ...
    def find_token(self, token_type: str) -> Iterator[_LeafT]: ...
    def scan_values(self, pred: Callable[[Any], bool]) -> Iterator[_LeafT]: ...
    def copy(self) -> "Tree[_LeafT]": ...
    def set(self, data: str, children: list[_LeafT | "Tree[_LeafT]"]) -> None: ...
    def __iter__(self) -> Iterator[_LeafT | "Tree[_LeafT]"]: ...
    def __len__(self) -> int: ...
    def __getitem__(self, index: int | slice) -> Any: ...
    def __repr__(self) -> str: ...
    def __eq__(self, other: object) -> bool: ...
    def __hash__(self) -> int: ...


class ParseTree(Tree[Token]):
    pass


class SlottedTree(Tree[Any]):
    __slots__: tuple[str, ...]


class TerminalDef:
    name: str
    pattern: "Pattern"
    priority: int

    def __init__(self, name: str, pattern: "Pattern", priority: int = ...) -> None: ...
    def __repr__(self) -> str: ...


class Pattern:
    value: str
    flags: frozenset[str]
    min_width: int
    max_width: int

    def __init__(self, value: str, flags: frozenset[str] = ..., raw_flags: str | None = ...) -> None: ...
    def to_regexp(self) -> str: ...
    def min_width(self) -> int: ...
    def max_width(self) -> int: ...


class Rule:
    origin: str
    expansion: list[str]
    alias: str | None
    options: Any

    def __init__(self, origin: str, expansion: list[str], alias: str | None = ..., options: Any = ...) -> None: ...
    def __repr__(self) -> str: ...


class PostLex:
    always_accept: Iterable[str]

    def process(self, stream: Iterator[Token]) -> Iterator[Token]: ...


class LarkOptions:
    start: list[str]
    debug: bool
    strict: bool
    transformer: "Transformer | None"
    propagate_positions: bool | str
    maybe_placeholders: bool
    cache: bool | str
    cache_grammar: bool
    regex: bool
    g_regex_flags: int
    keep_all_tokens: bool
    tree_class: type[Tree] | None
    parser: str
    lexer: str
    ambiguity: str
    postlex: PostLex | None
    priority: str | None
    lexer_callbacks: Mapping[str, Callable]
    use_bytes: bool
    ordered_sets: bool
    import_paths: Sequence[str]
    source_path: str | None

    def __init__(self, options_dict: Mapping[str, Any]) -> None: ...
    def serialize(self, memo: Any = ...) -> dict[str, Any]: ...
    @classmethod
    def deserialize(cls, data: Mapping[str, Any], memo: Mapping[int, Any] | None = ...) -> "LarkOptions": ...


class InteractiveParser:
    parser: Any
    lexer_thread: Any

    def feed_token(self, token: Token, is_end: bool = ...) -> None: ...
    def choices(self) -> dict[str, Any]: ...
    def accepts(self) -> set[str]: ...
    def feed_eof(self, last_token: Token | None = ...) -> None: ...
    def exhaust_lexer(self) -> None: ...
    def resume_parse(self) -> Any: ...
    def pretty(self) -> str: ...
    def as_immutable(self) -> "ImmutableInteractiveParser": ...


class ImmutableInteractiveParser:
    def feed_token(self, token: Token, is_end: bool = ...) -> "ImmutableInteractiveParser": ...
    def choices(self) -> dict[str, Any]: ...
    def accepts(self) -> set[str]: ...
    def resume_parse(self) -> Any: ...
    def pretty(self) -> str: ...


class ScanMatch(Generic[_ReturnT]):
    value: _ReturnT
    start: int
    end: int
    range: tuple[int, int]

    def __init__(self, value: _ReturnT, start: int, end: int) -> None: ...


class Lark(Generic[_ReturnT]):
    source_path: str
    source_grammar: str
    grammar: Any
    options: LarkOptions
    terminals: Sequence[TerminalDef]
    rules: Sequence[Rule]

    def __init__(self, grammar: str | IO[str] | Any, **options: Any) -> None: ...
    @classmethod
    def open(cls, grammar_filename: str, rel_to: str | None = ..., **options: Any) -> "Lark": ...
    @classmethod
    def open_from_package(cls, package: str, grammar_path: str, search_paths: Sequence[str] = ..., **options: Any) -> "Lark": ...
    def parse(self, text: str | bytes, start: str | None = ..., on_error: Callable[[UnexpectedInput], bool] | None = ...) -> _ReturnT: ...
    def lex(self, text: str | bytes, dont_ignore: bool = ...) -> Iterator[Token]: ...
    def scan(self, text: str | bytes, start: str | None = ...) -> Iterator[ScanMatch[_ReturnT]]: ...
    def parse_interactive(self, text: str | bytes | None = ..., start: str | None = ...) -> InteractiveParser: ...
    def get_terminal(self, name: str) -> TerminalDef: ...
    def save(self, f: IO[bytes], exclude_options: Iterable[str] = ...) -> None: ...
    @classmethod
    def load(cls, f: IO[bytes]) -> "Lark": ...
    def __repr__(self) -> str: ...


class Transformer(Generic[_LeafT, _ReturnT]):
    __visit_tokens__: bool

    def __init__(self, visit_tokens: bool = ...) -> None: ...
    def transform(self, tree: Tree[_LeafT]) -> _ReturnT: ...
    def transform_children(self, tree: Tree[_LeafT]) -> Any: ...
    def __default__(self, data: str, children: list[Any], meta: Meta) -> Any: ...
    def __default_token__(self, token: Token) -> Any: ...
    def __mul__(self, other: "Transformer") -> "TransformerChain": ...


class TransformerChain(Generic[_LeafT, _ReturnT]):
    transformers: tuple[Transformer, ...]

    def __init__(self, *transformers: Transformer) -> None: ...
    def transform(self, tree: Tree[_LeafT]) -> _ReturnT: ...
    def __mul__(self, other: Transformer) -> "TransformerChain": ...


class Transformer_InPlace(Transformer[_LeafT, _ReturnT]):
    def transform(self, tree: Tree[_LeafT]) -> _ReturnT: ...


class Transformer_InPlaceRecursive(Transformer[_LeafT, _ReturnT]):
    def transform(self, tree: Tree[_LeafT]) -> _ReturnT: ...


class Transformer_NonRecursive(Transformer[_LeafT, _ReturnT]):
    def transform(self, tree: Tree[_LeafT]) -> _ReturnT: ...


class Visitor(Generic[_LeafT]):
    def visit(self, tree: Tree[_LeafT]) -> Tree[_LeafT]: ...
    def visit_topdown(self, tree: Tree[_LeafT]) -> Tree[_LeafT]: ...
    def __default__(self, tree: Tree[_LeafT]) -> Tree[_LeafT]: ...


class Visitor_Recursive(Visitor[_LeafT]):
    def visit(self, tree: Tree[_LeafT]) -> Tree[_LeafT]: ...
    def visit_topdown(self, tree: Tree[_LeafT]) -> Tree[_LeafT]: ...


class Interpreter(Generic[_LeafT, _ReturnT]):
    def visit(self, tree: Tree[_LeafT]) -> _ReturnT: ...
    def visit_children(self, tree: Tree[_LeafT]) -> list[Any]: ...
    def __default__(self, tree: Tree[_LeafT]) -> Any: ...


class _DiscardType:
    pass


Discard: _DiscardType
logger: Any
__version__: str


def v_args(inline: bool = ..., meta: bool = ..., tree: bool = ..., wrapper: Callable | None = ...) -> Callable: ...
def visit_children_decor(func: Callable) -> Callable: ...
def merge_transformers(base_transformer: Transformer | None = ..., **transformers_to_merge: Transformer) -> Transformer: ...
def create_transformer(tree_class: type[Tree] = ..., transformer: Transformer | None = ..., callbacks: Mapping[str, Callable] | None = ...) -> Transformer: ...
