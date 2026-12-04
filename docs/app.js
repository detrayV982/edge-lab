// Draws the page from the values in data.js. Text is only ever set as text, never as HTML.
"use strict";

// Makes one element with optional text and class.
function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

// One labelled number inside a game card.
function numberBox(label, value) {
  const box = element("div");
  box.append(element("span", label), element("strong", value));
  return box;
}

// Gap text with a sign, so it is clear which side is higher.
function gapText(points) {
  if (points === null) return "n/a";
  const sign = points > 0 ? "+" : "";
  return sign + points + " points";
}

// The card for one upcoming game.
function gameCard(game) {
  const card = element("article", undefined, "game");
  const numbers = element("div", undefined, "numbers");
  const market = game.market_percent === null ? "Line not available" : game.market_percent + "%";
  numbers.append(numberBox("Model: home win", game.model_percent + "%"),
    numberBox("Market: home win", market), numberBox("Gap", gapText(game.gap_points)));
  card.append(element("h3", game.away + " at " + game.home),
    element("div", "Week " + game.week + ", " + game.date, "small"), numbers,
    element("p", game.explanation));
  return card;
}

// Fills the games list and says how old the data is.
function showGames(content) {
  document.getElementById("freshness").textContent =
    "Built " + content.built_on + " using results through " + content.results_through + ".";
  const list = document.getElementById("games");
  if (content.games.length === 0) list.append(element("p", "No upcoming games in the saved schedule."));
  content.games.forEach((game) => list.append(gameCard(game)));
}

showGames(window.EDGE_LAB);
