  add(11, 0.4, "clink8", .9);
  for (let i = 0; i < 12; i++) add(12, 1.6 * (1 - Math.pow(1 - i / 12, 0.5)), "tick8", .5); add(12, 1.65, "ding", .8);
  for (let b = 0.15; b < cutN(13).dur - 0.1; b += 0.55) add(13, b, "heart8", .9);
  for (let b = 0.15; b < cutN(14).dur - 0.2; b += 0.55) add(14, b, "heart8", .6);
  for (let i = 0; i < 4; i++) add(15, EV.cup(i) + 0.15, "clink8", .8); add(15, 1.85, "warn8", 1);
  for (let i = 0; i < 3; i++) add(16, 0.15 + i * 0.2 + 0.2, "clink8", .7);
  for (let i = 0; i < 3; i++) add(17, 0.4 + i * 0.3, "blip8", .6);
  add(18, 0.2, "fizz8", 1); add(18, 1.6, "ding", .7);
  add(19, 0.15, "jingle8", 1); add(19, cutN(19).dur - 0.5, "swipe8", .5);
