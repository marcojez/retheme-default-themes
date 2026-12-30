// Where to write a title so that its capitals are in the middle of the bar. Centring the whole line leaves them too
// high or too low, by how much room the font keeps above and below its letters.
import QtQuick

FontMetrics {
    readonly property rect capital: tightBoundingRect("H") // from the baseline; may have a margin all around

    function above(text, height) {
        return Math.round(height / 2 - text.baselineOffset - capital.y - capital.height / 2);
    }
}
