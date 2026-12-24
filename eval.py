from main import classify

examples = [                       # message, correct topic
    ("love your store", "other"),
    ("do you sell gift cards?", "other"),
    ("write a poem", "other"),
    ("my mug arrived cracked", "broken_item"),
    ("the screen was shattered when I opened the box", "broken_item"),
    ("I was charged twice", "billing"),
    ("why is there an extra fee on my card?", "billing"),
    ("my package still hasn't come", "late_delivery"),
    ("where is order 4521?", "late_delivery"),
    ("it's been two weeks and nothing arrived", "late_delivery"),
]

correct = 0
for message, expected in examples:
    ticket = classify(message)
    got = ticket.topic if ticket else "invalid"
    if got == expected:
        correct += 1
    mark = "PASS" if got == expected else "FAIL"
    print(mark, "|", message, "| expected:", expected, "| got:", got)

print("Score:", correct, "/", len(examples))