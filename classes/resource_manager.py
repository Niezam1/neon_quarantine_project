from settings import (
    BATTERY_COST_PER_CROSSING,
    INFECTION_RATE_FULL,
    INFECTION_RATE_PARTIAL,
    INFECTION_RATE_UNPROTECTED,
    MAX_INFECTION,
    STARTING_BATTERY,
    STARTING_INFECTION,
    TIME_LIMIT,
)


class ResourceManager:
    # Controls the timer, infection level, and ferry battery.

    def __init__(self):
        self.reset()

    def reset(self):
        self.time_remaining = TIME_LIMIT
        self.infection_level = STARTING_INFECTION
        self.battery = STARTING_BATTERY
        self.infection_status_key = "infection_partial"

    def can_afford_crossing(self):
        return self.battery >= BATTERY_COST_PER_CROSSING

    def consume_battery(self):
        self.battery = max(
            0.0,
            self.battery - BATTERY_COST_PER_CROSSING,
        )

    def update(self, delta_time, entities, ferry):
        self.time_remaining = max(
            0.0,
            self.time_remaining - delta_time,
        )
        self.update_infection(delta_time, entities, ferry)

    def update_infection(self, delta_time, entities, ferry):
        infected = next(
            (
                entity
                for entity in entities
                if entity.name == "Infected"
            ),
            None,
        )

        if infected is None:
            return

        if infected.on_ferry:
            nearby_entities = ferry.passengers
        else:
            nearby_entities = [
                entity
                for entity in entities
                if entity.side == infected.side
                and not entity.on_ferry
            ]

        nearby_names = {
            entity.name
            for entity in nearby_entities
        }

        doctor_present = "Doctor" in nearby_names
        medicine_present = "Medicine" in nearby_names

        if doctor_present and medicine_present:
            rate = INFECTION_RATE_FULL
            self.infection_status_key = "infection_treatment"
        elif doctor_present or medicine_present:
            rate = INFECTION_RATE_PARTIAL
            self.infection_status_key = "infection_partial"
        else:
            rate = INFECTION_RATE_UNPROTECTED
            self.infection_status_key = "infection_rising"

        self.infection_level += rate * delta_time
        self.infection_level = max(
            0.0,
            min(MAX_INFECTION, self.infection_level),
        )

    def get_failure_reason_key(self):
        if self.time_remaining <= 0:
            return "failure_time"

        if self.infection_level >= MAX_INFECTION:
            return "failure_infection"

        return ""
