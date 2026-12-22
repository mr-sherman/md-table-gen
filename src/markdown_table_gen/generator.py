import re

# Characters that CommonMark/GFM treat as inline syntax inside a table cell.
# A backslash before any ASCII punctuation is always a literal in CommonMark,
# so over-escaping is safe; under-escaping corrupts the rendered table.
_MD_SPECIAL = re.compile(r"([\\`*_\[\]<>|~&!])")


# An unescaped pipe: preceded by an even number of backslashes (incl. none).
_UNESCAPED_PIPE = re.compile(r"(?<!\\)((?:\\\\)*)\|")


def escape_structure(value) -> str:
    """Escape only what would break the table layout: pipes and newlines.

    Pipes already written as ``\\|`` are left as they are.
    """
    text = str(value).replace("\r\n", "\n").replace("\r", "\n")
    text = _UNESCAPED_PIPE.sub(r"\1\\|", text)
    return text.replace("\n", "<br>")


def escape_cell(value) -> str:
    """Return str(value) escaped so a renderer shows it literally in a cell."""
    text = str(value).replace("\r\n", "\n").replace("\r", "\n")
    text = _MD_SPECIAL.sub(r"\\\1", text)
    return text.replace("\n", "<br>")


class MDTableGenerator:
    def _mtg_make_table_line(self, fields, escape=None):
        if escape is None:
            escape = self.escape
        table_row = ["| "]
        for i in range(len(fields)):
            table_row.append(escape_cell(fields[i]) if escape else escape_structure(fields[i]))
            if i < len(fields) - 1:
                table_row.append(" | ")
        table_row.append(" |")
        return " ".join(table_row)
        
    def _mtg_make_table_header_sep(self, fields):
        header_separator = [" ------- " for f in fields]
        return header_separator
    
    def __init__(self, header:list, escape:bool=True):
        """Create a table with the given column names.

        escape: when True (default), markdown-significant characters in
        headers and cells are escaped so they render literally. Pass False
        to keep your own markdown (e.g. **bold** or links) in cells. Pipes
        and newlines are still escaped, because they would break the table.
        """
        self.escape = escape
        self.header = header
        self.rows = []
        self.header_seperator = self._mtg_make_table_header_sep(header)


    def add_row(self, row:list):
        if len(row) != len(self.header):
            raise IndexError("Row length does not match column header length")
        self.rows.append(row)

    def make_table_string(self) -> str:
        table_lines = [self._mtg_make_table_line(self.header),
                      self._mtg_make_table_line(self.header_seperator, escape=False)]
        for t in self.rows:
            table_lines.append(self._mtg_make_table_line(t))
        
        table_str = ("\n").join(table_lines)
        return table_str
    
    def write_table_string(self, f):
        f.write(self.make_table_string())
