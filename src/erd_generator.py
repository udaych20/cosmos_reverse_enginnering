"""Generate a Mermaid entity-relationship diagram."""


class MermaidGenerator:
    def generate(self, relationships: list[dict[str, object]]) -> str:
        lines = ["erDiagram"]
        for relationship in relationships:
            containers = list(relationship["containers"])
            root = self._entity(containers[0])
            field = str(relationship["field"]).replace('"', "'")
            for child in containers[1:]:
                lines.append(f'    {root} ||--o{{ {self._entity(child)} : "{field}"')
        if len(lines) == 1:
            lines.append("    %% No cross-container relationships detected")
        return "\n".join(lines) + "\n"

    @staticmethod
    def _entity(name: object) -> str:
        safe = "".join(char if str(char).isalnum() else "_" for char in str(name))
        return safe or "Unnamed"

