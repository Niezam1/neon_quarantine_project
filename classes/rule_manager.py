class RuleManager:
    # Validates the safety constraints on both riverbanks.

    def validate_bank(self, entities, side):
        names = {
            entity.name
            for entity in entities
            if entity.side == side
        }

        infected_present = "Infected" in names
        civilian_present = "Civilian" in names
        doctor_present = "Doctor" in names
        robot_present = "Robot" in names
        medicine_present = "Medicine" in names

        if infected_present and civilian_present:
            if not (doctor_present or medicine_present):
                return False, "unsafe_civilian", side

        if infected_present and medicine_present:
            if not (doctor_present or robot_present):
                return False, "unsafe_medicine", side

        return True, "", ""

    def validate_projected_crossing(
        self,
        entities,
        selected_entities,
        ferry_side,
    ):
        destination_side = "right" if ferry_side == "left" else "left"
        original_sides = {
            entity: entity.side
            for entity in selected_entities
        }

        for entity in selected_entities:
            entity.side = destination_side

        left_result = self.validate_bank(entities, "left")
        right_result = self.validate_bank(entities, "right")

        for entity, original_side in original_sides.items():
            entity.side = original_side

        if not left_result[0]:
            return left_result

        if not right_result[0]:
            return right_result

        return True, "", ""
