from itertools import combinations, permutations

# Calculate the percentage of booking requests successfully accepted
def calculate_acceptance_rate(total_requests, accepted_requests):

    if total_requests == 0:
        return 0
    return (accepted_requests / total_requests) * 100

def calculate_total_energy(bookings):
    return sum(booking["energy"] for booking in bookings)

# Calculate the percentage of resources used during allocation
def calculate_resource_utilization(bookings, total_resources):

    if total_resources == 0:
        return 0

    used_resources = len(set(
        booking["resource"] for booking in bookings
    ))
    return (used_resources / total_resources) * 100

# Check whether a resource satisfies the booking requirements
def is_suitable(request, resource):

    return (
        resource["type"] == request["type"]
        and resource["capacity"] >= request["participants"]
        and all(
            facility in resource["facilities"]
            for facility in request["facilities"]
        )
    )

# Allocate resources using First-In, First-Out (FIFO)
def fifo_allocation(requests, resources):

    bookings = []
    used_resources = []

    for request in requests:

        for resource in resources:

            if resource["name"] in used_resources:
                continue

            if is_suitable(request, resource):

                bookings.append({
                    "request": request,
                    "resource": resource["name"],
                    "energy": (
                        resource["energy_per_hour"]
                        * request["duration"]
                    )
                })

                used_resources.append(resource["name"])
                break
    return bookings


# Find an allocation that maximizes accepted requests while minimizing total energy consumption
def intelligent_allocation(requests, resources):

    best_bookings = []
    best_energy = float("inf")

    for count in range(
        min(len(requests), len(resources)), 0, -1
    ):

        found_allocation = False

        for selected_requests in combinations(
            enumerate(requests), count
        ):

            for selected_resources in permutations(
                resources, count
            ):

                bookings = []
                total_energy = 0
                valid_allocation = True

                for (index, request), resource in zip(
                    selected_requests, selected_resources
                ):

                    if not is_suitable(request, resource):
                        valid_allocation = False
                        break

                    energy = (
                        resource["energy_per_hour"]
                        * request["duration"]
                    )

                    bookings.append({
                        "request": request,
                        "resource": resource["name"],
                        "energy": energy
                    })

                    total_energy += energy

                if valid_allocation:

                    found_allocation = True

                    if total_energy < best_energy:
                        best_energy = total_energy
                        best_bookings = bookings

        if found_allocation:
            break
    return best_bookings

def display_results(
    method, bookings, total_requests, total_resources
):

    acceptance = calculate_acceptance_rate(
        total_requests, len(bookings)
    )

    energy = calculate_total_energy(bookings)

    utilization = calculate_resource_utilization(
        bookings, total_resources
    )

    print(f"\n{method}")
    print("-" * 45)

    print(f"Accepted Bookings: {len(bookings)}")

    print("Allocated Resources:")

    for booking in bookings:

        print(
            f"- {booking['resource']} "
            f"({booking['energy']:.2f} kWh)"
        )

    print(f"Acceptance Rate: {acceptance:.2f}%")
    print(f"Energy Consumption: {energy:.2f} kWh")
    print(f"Resource Utilization: {utilization:.2f}%")