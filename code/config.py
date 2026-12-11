ARRIVAL_RATE = 3

SERVICE_RATES = {
    1: 5,
    2: 3,
    3: 3,
    4: 5
}

ROUTING = {
    1: {
        2: 0.4,
        3: 0.6
    },
    2: {
        4: 1.0
    },
    3: {
        4: 1.0
    },
    4: {
        1: 0.1,
        None: 0.9
    }
}
